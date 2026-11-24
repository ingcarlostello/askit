"""Migration 0012's grants: askit_app reads the five billing tables, writes
only the first three and deletes from none (8.4d's scripts delete, as the
owner role). The tables have no business_id, so no Row-Level Security: the
grants are their barrier (rules, 16)."""

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

pytestmark = pytest.mark.db


@pytest.mark.parametrize(
    "statement",
    [
        "SELECT count(*) FROM accounts",
        "SELECT count(*) FROM subscriptions",
        "SELECT count(*) FROM processed_webhook_events",
        "SELECT count(*) FROM deleted_accounts",
        "SELECT count(*) FROM retired_public_slugs",
    ],
)
async def test_the_app_role_reads_every_billing_table(
    app_sessions: async_sessionmaker[AsyncSession], db_engine: AsyncEngine, statement: str
) -> None:
    async with app_sessions() as session:
        count = await session.scalar(text(statement))

    assert count == 0


@pytest.mark.parametrize(
    "statement",
    [
        "INSERT INTO deleted_accounts (user_id) VALUES ('user_gone')",
        "INSERT INTO retired_public_slugs (slug) VALUES ('la-esquina')",
        "DELETE FROM accounts",
        "DELETE FROM subscriptions",
        "DELETE FROM processed_webhook_events",
        "UPDATE processed_webhook_events SET event_type = 'other'",
    ],
)
async def test_the_app_role_cannot_write_what_belongs_to_the_owner_role(
    app_sessions: async_sessionmaker[AsyncSession], db_engine: AsyncEngine, statement: str
) -> None:
    async with app_sessions() as session:
        with pytest.raises(DBAPIError, match="permission denied"):
            await session.execute(text(statement))


async def test_the_app_role_keeps_an_account(
    app_sessions: async_sessionmaker[AsyncSession], db_engine: AsyncEngine
) -> None:
    async with app_sessions() as session:
        await session.execute(text("INSERT INTO accounts (user_id) VALUES ('user_buyer')"))
        await session.execute(text("UPDATE accounts SET locale = 'es'"))
        await session.commit()

    async with db_engine.connect() as connection:
        locale = await connection.scalar(text("SELECT locale FROM accounts"))
    assert locale == "es"
