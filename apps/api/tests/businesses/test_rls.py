"""Row-Level Security and grants on businesses (migrations 0011 and 0015).
askit_app still finds any business before binding one, as the dashboard, the
demo and the link do, and creates the owner's. Bound to its business, it only
sets that business's link address, once, and nothing else of it (plan, 8.3),
and it deletes only that business, never a demo one (8.7). The queries here
are deliberately unfiltered, so only the policy keeps businesses apart
(rules, 16)."""

import re
from uuid import UUID

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.businesses.constants import PUBLIC_KEY_PATTERN
from askit_api.businesses.service import BusinessService
from askit_api.core.db import bind_business
from tests.assistant.seed import seed_settings
from tests.suggestions.seed import seed_business, seed_document

pytestmark = pytest.mark.db

type Sessions = async_sessionmaker[AsyncSession]


@pytest.fixture
async def three_businesses(db_engine: AsyncEngine) -> tuple[UUID, UUID, UUID]:
    """La Terraza without an address, El Fogón at /c/el-fogon, and a demo."""
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")
        fogon = await seed_business(connection, "user_owner_b")
        demo = await seed_business(connection, "user_terraza_admin")
        await connection.execute(
            text("UPDATE businesses SET public_slug = 'el-fogon' WHERE id = :id"), {"id": fogon}
        )
        await connection.execute(
            text("UPDATE businesses SET demo_slug = 'la-terraza' WHERE id = :id"), {"id": demo}
        )
    return terraza, fogon, demo


async def addresses(db_engine: AsyncEngine) -> dict[UUID, str | None]:
    async with db_engine.connect() as connection:
        rows = await connection.execute(text("SELECT id, public_slug FROM businesses"))
        return {row.id: row.public_slug for row in rows}


async def set_every_address(session: AsyncSession, slug: str) -> list[UUID]:
    """Gives `slug` to every business the policy lets through: the ids it changed."""
    statement = text("UPDATE businesses SET public_slug = :slug RETURNING id")
    return list(await session.scalars(statement, {"slug": slug}))


async def test_an_unbound_session_still_finds_and_creates_businesses(
    app_sessions: Sessions, three_businesses: tuple[UUID, UUID, UUID]
) -> None:
    terraza, fogon, demo = three_businesses

    async with app_sessions() as session:
        service = BusinessService(session)
        by_owner = await service.ensure_for_owner("user_owner_a")
        by_link = await service.find_by_link("el-fogon")
        by_demo = await service.find_demo("la-terraza")
        created = await service.ensure_for_owner("user_owner_fogon")

    assert (by_owner.id, by_link and by_link.id, by_demo and by_demo.id) == (terraza, fogon, demo)
    assert created.id not in three_businesses


async def test_every_business_gets_its_own_public_key(
    db_engine: AsyncEngine, three_businesses: tuple[UUID, UUID, UUID]
) -> None:
    async with db_engine.connect() as connection:
        keys = list(await connection.scalars(text("SELECT public_key FROM businesses")))

    assert len(set(keys)) == 3
    assert all(re.fullmatch(PUBLIC_KEY_PATTERN, key) for key in keys)


async def test_a_bound_session_sets_only_its_business_address(
    app_sessions: Sessions, db_engine: AsyncEngine, three_businesses: tuple[UUID, UUID, UUID]
) -> None:
    terraza, fogon, demo = three_businesses

    async with app_sessions() as session:
        await bind_business(session, terraza)
        updated = await set_every_address(session, "la-terraza-co")
        await session.commit()

    assert updated == [terraza]
    assert await addresses(db_engine) == {terraza: "la-terraza-co", fogon: "el-fogon", demo: None}


async def test_an_address_once_set_stays(
    app_sessions: Sessions, db_engine: AsyncEngine, three_businesses: tuple[UUID, UUID, UUID]
) -> None:
    _, fogon, _ = three_businesses

    async with app_sessions() as session:
        await bind_business(session, fogon)
        updated = await set_every_address(session, "otro-fogon")
        await session.commit()

    assert updated == []
    assert (await addresses(db_engine))[fogon] == "el-fogon"


async def test_an_unbound_session_sets_no_address(
    app_sessions: Sessions, db_engine: AsyncEngine, three_businesses: tuple[UUID, UUID, UUID]
) -> None:
    terraza, _, _ = three_businesses

    async with app_sessions() as session:
        updated = await set_every_address(session, "la-terraza-co")
        await session.commit()

    assert updated == []
    assert (await addresses(db_engine))[terraza] is None


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE businesses SET demo_slug = 'mi-demo'",
        "UPDATE businesses SET public_key = 'pk_00000000000000000000'",
        "UPDATE businesses SET owner_user_id = 'user_owner_b'",
    ],
)
async def test_nothing_else_of_a_business_can_change(
    app_sessions: Sessions, three_businesses: tuple[UUID, UUID, UUID], statement: str
) -> None:
    terraza, _, _ = three_businesses

    async with app_sessions() as session:
        await bind_business(session, terraza)
        with pytest.raises(DBAPIError, match="permission denied"):
            await session.execute(text(statement))


async def delete_businesses(session: AsyncSession, other_than: UUID | None = None) -> list[UUID]:
    """Deletes every business the policy lets through, or only those other
    than `other_than`: the ids it deleted."""
    if other_than is None:
        return list(await session.scalars(text("DELETE FROM businesses RETURNING id")))
    statement = text("DELETE FROM businesses WHERE id <> :id RETURNING id")
    return list(await session.scalars(statement, {"id": other_than}))


async def remaining(db_engine: AsyncEngine, query: str) -> set[UUID]:
    async with db_engine.connect() as connection:
        return set(await connection.scalars(text(query)))


async def test_a_bound_session_deletes_its_business_and_everything_of_it(
    app_sessions: Sessions, db_engine: AsyncEngine, three_businesses: tuple[UUID, UUID, UUID]
) -> None:
    terraza, fogon, demo = three_businesses
    async with db_engine.begin() as connection:
        for business_id, name in ((terraza, "La Terraza"), (fogon, "El Fogón")):
            await seed_settings(connection, business_id, name)
            await seed_document(connection, business_id, "carta.md", ["Risotto de hongos"])

    async with app_sessions() as session:
        await bind_business(session, terraza)
        deleted = await delete_businesses(session)
        await session.commit()

    assert deleted == [terraza]
    assert await remaining(db_engine, "SELECT id FROM businesses") == {fogon, demo}
    # Its rows follow by cascade, which Postgres runs as the tables' owner.
    for query in (
        "SELECT business_id FROM assistant_settings",
        "SELECT business_id FROM documents",
        "SELECT business_id FROM chunks",
    ):
        assert await remaining(db_engine, query) == {fogon}, query


async def test_an_unbound_session_deletes_no_business(
    app_sessions: Sessions, db_engine: AsyncEngine, three_businesses: tuple[UUID, UUID, UUID]
) -> None:
    async with app_sessions() as session:
        deleted = await delete_businesses(session)
        await session.commit()

    assert deleted == []
    assert await remaining(db_engine, "SELECT id FROM businesses") == set(three_businesses)


async def test_a_bound_session_never_deletes_another_business(
    app_sessions: Sessions, db_engine: AsyncEngine, three_businesses: tuple[UUID, UUID, UUID]
) -> None:
    terraza, _, _ = three_businesses

    async with app_sessions() as session:
        await bind_business(session, terraza)
        deleted = await delete_businesses(session, other_than=terraza)
        await session.commit()

    assert deleted == []
    assert await remaining(db_engine, "SELECT id FROM businesses") == set(three_businesses)


async def test_a_demo_business_is_never_deleted_even_when_bound(
    app_sessions: Sessions, db_engine: AsyncEngine, three_businesses: tuple[UUID, UUID, UUID]
) -> None:
    _, _, demo = three_businesses

    async with app_sessions() as session:
        await bind_business(session, demo)
        deleted = await delete_businesses(session)
        await session.commit()

    assert deleted == []
    assert await remaining(db_engine, "SELECT id FROM businesses") == set(three_businesses)
