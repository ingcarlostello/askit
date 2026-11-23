"""Setting a link's address once (plan, 8.3) when another request got there
first, between the service's checks and the update."""

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.businesses import repository
from askit_api.core.db import bind_business
from tests.suggestions.seed import seed_business

pytestmark = pytest.mark.db


async def test_an_address_another_business_took_meanwhile_is_taken(
    db_engine: AsyncEngine, app_sessions: async_sessionmaker[AsyncSession]
) -> None:
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")
        fogon = await seed_business(connection, "user_owner_b")
        await connection.execute(
            text("UPDATE businesses SET public_slug = 'la-terraza' WHERE id = :id"), {"id": fogon}
        )

    async with app_sessions() as session:
        await bind_business(session, terraza)
        outcome = await repository.set_public_slug_once(session, terraza, "la-terraza")
        # The savepoint keeps the session usable.
        is_usable = await session.scalar(text("SELECT true"))

    assert (outcome, is_usable) == ("taken", True)


async def test_a_business_that_got_an_address_meanwhile_keeps_it(
    db_engine: AsyncEngine, app_sessions: async_sessionmaker[AsyncSession]
) -> None:
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")
        await connection.execute(
            text("UPDATE businesses SET public_slug = 'la-terraza' WHERE id = :id"),
            {"id": terraza},
        )

    async with app_sessions() as session:
        await bind_business(session, terraza)
        outcome = await repository.set_public_slug_once(session, terraza, "otra-terraza")

    assert outcome == "already_set"
