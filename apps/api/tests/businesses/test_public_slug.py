"""The database's own guard on the link's address (migration 0010), whatever
writes it: it keeps its format, a demo business never gets one, and the app
role can't set it."""

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.core.db import bind_business
from tests.suggestions.seed import seed_business

pytestmark = pytest.mark.db


@pytest.mark.parametrize("slug", ["ab", "La-Esquina", "la--esquina"])
async def test_an_address_out_of_format_is_refused(db_engine: AsyncEngine, slug: str) -> None:
    async with db_engine.begin() as connection:
        business = await seed_business(connection, "user_owner_a")

    with pytest.raises(IntegrityError, match="public_slug_format"):
        async with db_engine.begin() as connection:
            await connection.execute(
                text("UPDATE businesses SET public_slug = :slug WHERE id = :id"),
                {"slug": slug, "id": business},
            )


async def test_a_demo_business_cannot_get_an_address(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_terraza_admin")

    with pytest.raises(IntegrityError, match="public_slug_not_on_a_demo"):
        async with db_engine.begin() as connection:
            await connection.execute(
                text(
                    "UPDATE businesses SET demo_slug = 'la-terraza', public_slug = 'terraza-chat'"
                    " WHERE id = :id"
                ),
                {"id": terraza},
            )


async def test_the_app_role_cannot_set_an_address(
    db_engine: AsyncEngine, app_sessions: async_sessionmaker[AsyncSession]
) -> None:
    async with db_engine.begin() as connection:
        business = await seed_business(connection, "user_owner_a")

    async with app_sessions() as session:
        await bind_business(session, business)
        with pytest.raises(DBAPIError, match="permission denied"):
            await session.execute(text("UPDATE businesses SET public_slug = 'la-esquina'"))
