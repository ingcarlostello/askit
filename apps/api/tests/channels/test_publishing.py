"""Publishing a business's link as the owner role, as scripts/set_public_link.py
does (plan, 8.2): its address, then the link on or off."""

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.channels.publishing import LinkChange, LinkRefusedError, LinkState, set_public_link
from tests.suggestions.seed import seed_business

pytestmark = pytest.mark.db


async def publish(db_engine: AsyncEngine, owner_user_id: str, change: LinkChange) -> LinkState:
    async with db_engine.begin() as connection:
        return await set_public_link(connection, owner_user_id, change)


async def refusal(db_engine: AsyncEngine, owner_user_id: str, change: LinkChange) -> str:
    with pytest.raises(LinkRefusedError) as refused:
        await publish(db_engine, owner_user_id, change)
    return refused.value.reason


async def mark_demo(db_engine: AsyncEngine, owner_user_id: str, demo_slug: str) -> None:
    async with db_engine.begin() as connection:
        await connection.execute(
            text("UPDATE businesses SET demo_slug = :slug WHERE owner_user_id = :owner"),
            {"slug": demo_slug, "owner": owner_user_id},
        )


async def test_sets_the_address_and_leaves_the_link_off(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        business = await seed_business(connection, "user_owner_a")

    state = await publish(db_engine, "user_owner_a", LinkChange(slug="la-esquina"))

    assert state == LinkState(
        business_id=business, slug="la-esquina", is_enabled=False, has_name=False
    )


async def test_turns_the_link_on_and_off_and_keeps_its_address(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        await seed_business(connection, "user_owner_a")

    on = await publish(db_engine, "user_owner_a", LinkChange(slug="la-esquina", is_enabled=True))
    off = await publish(db_engine, "user_owner_a", LinkChange(is_enabled=False))

    assert (on.slug, on.is_enabled) == ("la-esquina", True)
    assert (off.slug, off.is_enabled) == ("la-esquina", False)


async def test_the_link_needs_an_address_before_it_goes_on(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        await seed_business(connection, "user_owner_a")

    assert await refusal(db_engine, "user_owner_a", LinkChange(is_enabled=True)) == "no_address"


async def test_a_malformed_address_is_refused(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        await seed_business(connection, "user_owner_a")

    assert await refusal(db_engine, "user_owner_a", LinkChange(slug="La Esquina")) == "format"


async def test_a_reserved_address_needs_the_owner_roles_leave(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        await seed_business(connection, "user_owner_a")

    refused = await refusal(db_engine, "user_owner_a", LinkChange(slug="help"))
    allowed = await publish(db_engine, "user_owner_a", LinkChange(slug="help", allow_reserved=True))

    assert (refused, allowed.slug) == ("reserved", "help")


async def test_an_address_is_never_another_businesss_or_a_demos(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        for owner in ("user_owner_a", "user_owner_b", "user_terraza_admin"):
            await seed_business(connection, owner)
    await publish(db_engine, "user_owner_b", LinkChange(slug="el-fogon"))
    await mark_demo(db_engine, "user_terraza_admin", "la-terraza")

    taken = await refusal(db_engine, "user_owner_a", LinkChange(slug="el-fogon"))
    demos = await refusal(db_engine, "user_owner_a", LinkChange(slug="la-terraza"))

    assert (taken, demos) == ("taken", "demo_slug")


async def test_a_deleted_business_address_stays_retired_for_twelve_months(
    db_engine: AsyncEngine,
) -> None:
    async with db_engine.begin() as connection:
        await seed_business(connection, "user_owner_a")
        await connection.execute(
            text(
                "INSERT INTO retired_public_slugs (slug, retired_at) VALUES"
                " ('la-esquina', now() - interval '364 days'),"
                " ('el-fogon', now() - interval '366 days')"
            )
        )

    retired = await refusal(db_engine, "user_owner_a", LinkChange(slug="la-esquina"))
    free_again = await publish(db_engine, "user_owner_a", LinkChange(slug="el-fogon"))

    assert (retired, free_again.slug) == ("retired", "el-fogon")


async def test_a_demo_business_never_gets_a_link(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        await seed_business(connection, "user_terraza_admin")
    await mark_demo(db_engine, "user_terraza_admin", "la-terraza")

    refused = await refusal(db_engine, "user_terraza_admin", LinkChange(slug="terraza-chat"))

    assert refused == "demo_business"


async def test_an_account_without_a_business_is_told_so(db_engine: AsyncEngine) -> None:
    assert await refusal(db_engine, "user_nobody", LinkChange(slug="la-esquina")) == "no_business"


async def test_says_whether_the_business_has_a_name(db_engine: AsyncEngine) -> None:
    # A link only answers once its business has a name (plan, 8.2c).
    async with db_engine.begin() as connection:
        business = await seed_business(connection, "user_owner_a")
        await connection.execute(
            text("INSERT INTO assistant_settings (business_id, name) VALUES (:id, 'La Esquina')"),
            {"id": business},
        )

    state = await publish(db_engine, "user_owner_a", LinkChange(slug="la-esquina"))

    assert state.has_name
