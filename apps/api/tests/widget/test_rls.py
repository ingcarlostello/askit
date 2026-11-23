"""Row-Level Security and grants on widget_logos (migration 0011): askit_app
only reads and writes the logo of the business bound to the transaction. The
queries here are deliberately unfiltered, so only the policy keeps businesses
apart (rules, 16)."""

from uuid import UUID

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.core.db import bind_business
from tests.suggestions.seed import seed_business
from tests.widget.images import PNG, WEBP

pytestmark = pytest.mark.db

type Sessions = async_sessionmaker[AsyncSession]

INSERT_LOGO = text(
    "INSERT INTO widget_logos (business_id, content_type, image, digest)"
    " VALUES (:id, 'image/png', :image, :digest)"
)


@pytest.fixture
async def two_logos(db_engine: AsyncEngine) -> tuple[UUID, UUID]:
    """La Terraza's logo and El Fogón's."""
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")
        fogon = await seed_business(connection, "user_owner_b")
        for business, digest in ((terraza, "a" * 64), (fogon, "b" * 64)):
            await connection.execute(INSERT_LOGO, {"id": business, "image": PNG, "digest": digest})
    return terraza, fogon


async def test_a_bound_session_reads_only_its_business_logo(
    app_sessions: Sessions, two_logos: tuple[UUID, UUID]
) -> None:
    terraza, _ = two_logos

    async with app_sessions() as session:
        await bind_business(session, terraza)
        found = list(await session.scalars(text("SELECT business_id FROM widget_logos")))

    assert found == [terraza]


async def test_an_unbound_session_reads_no_logo(
    app_sessions: Sessions, two_logos: tuple[UUID, UUID]
) -> None:
    async with app_sessions() as session:
        found = list(await session.scalars(text("SELECT business_id FROM widget_logos")))

    assert found == []


async def test_a_bound_session_changes_and_removes_only_its_business_logo(
    app_sessions: Sessions, db_engine: AsyncEngine, two_logos: tuple[UUID, UUID]
) -> None:
    terraza, fogon = two_logos

    async with app_sessions() as session:
        await bind_business(session, fogon)
        changed = list(
            await session.scalars(
                text("UPDATE widget_logos SET image = :image RETURNING business_id"),
                {"image": WEBP},
            )
        )
        removed = list(
            await session.scalars(text("DELETE FROM widget_logos RETURNING business_id"))
        )
        await session.commit()
    async with db_engine.connect() as connection:
        left = list(await connection.scalars(text("SELECT business_id FROM widget_logos")))

    assert (changed, removed, left) == ([fogon], [fogon], [terraza])


async def test_a_bound_session_cannot_add_another_business_logo(
    app_sessions: Sessions, two_logos: tuple[UUID, UUID]
) -> None:
    terraza, _ = two_logos
    async with app_sessions() as session:
        await bind_business(session, terraza)
        await session.execute(text("DELETE FROM widget_logos"))
        other = await session.scalar(
            text("SELECT id FROM businesses WHERE owner_user_id = 'user_owner_b'")
        )

        with pytest.raises(DBAPIError, match="row-level security"):
            await session.execute(INSERT_LOGO, {"id": other, "image": PNG, "digest": "c" * 64})
