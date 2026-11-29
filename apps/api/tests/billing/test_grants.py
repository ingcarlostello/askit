"""The grants on the billing tables. askit_app reads the five and writes the
first three (migration 0012). From migration 0015, for Account (plan, 8.7), it
also deletes an account's rows and writes the tombstone and the retired
address, again on a rerun. It never deletes a webhook delivery, a tombstone or
a retired address, and never changes a delivery. The tables have no
business_id, so no Row-Level Security: the grants are their barrier (rules,
16)."""

from datetime import UTC, datetime

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.billing import repository as billing_repository
from askit_api.businesses import repository as businesses_repository
from tests.billing.seed import seed_checkout, seed_subscription

pytestmark = pytest.mark.db

type Sessions = async_sessionmaker[AsyncSession]

FIRST_RUN = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
RERUN = datetime(2026, 11, 24, 12, 5, tzinfo=UTC)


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
    app_sessions: Sessions, db_engine: AsyncEngine, statement: str
) -> None:
    async with app_sessions() as session:
        count = await session.scalar(text(statement))

    assert count == 0


@pytest.mark.parametrize(
    "statement",
    [
        "DELETE FROM processed_webhook_events",
        "DELETE FROM deleted_accounts",
        "DELETE FROM retired_public_slugs",
        "UPDATE processed_webhook_events SET event_type = 'other'",
        "UPDATE deleted_accounts SET user_id = 'user_other'",
        "UPDATE retired_public_slugs SET slug = 'otra-esquina'",
    ],
)
async def test_the_app_role_cannot_write_what_belongs_to_the_owner_role(
    app_sessions: Sessions, db_engine: AsyncEngine, statement: str
) -> None:
    async with app_sessions() as session:
        with pytest.raises(DBAPIError, match="permission denied"):
            await session.execute(text(statement))


async def test_the_app_role_keeps_an_account(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with app_sessions() as session:
        await session.execute(text("INSERT INTO accounts (user_id) VALUES ('user_buyer')"))
        await session.execute(text("UPDATE accounts SET locale = 'es'"))
        await session.commit()

    async with db_engine.connect() as connection:
        locale = await connection.scalar(text("SELECT locale FROM accounts"))
    assert locale == "es"


async def test_the_app_role_deletes_an_accounts_rows(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        await seed_checkout(connection, "user_leaving", FIRST_RUN)
        await seed_subscription(connection, "user_leaving")
        await connection.execute(
            text("INSERT INTO demo_question_counts VALUES ('user_leaving', '2026-11-20', 3)")
        )

    async with app_sessions() as session:
        for statement in (
            "DELETE FROM accounts WHERE user_id = 'user_leaving'",
            "DELETE FROM subscriptions WHERE user_id = 'user_leaving'",
            "DELETE FROM demo_question_counts WHERE user_id = 'user_leaving'",
        ):
            await session.execute(text(statement))
        await session.commit()

    async with db_engine.connect() as connection:
        for query in (
            "SELECT count(*) FROM accounts",
            "SELECT count(*) FROM subscriptions",
            "SELECT count(*) FROM demo_question_counts",
        ):
            assert await connection.scalar(text(query)) == 0, query


async def test_the_app_role_writes_the_tombstone_and_the_retired_address_again_on_a_rerun(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    for now in (FIRST_RUN, RERUN):
        async with app_sessions() as session:
            await billing_repository.write_tombstone(session, "user_leaving", now)
            await businesses_repository.retire_slug(session, "la-esquina", now)
            await session.commit()

    async with db_engine.connect() as connection:
        deleted_at = await connection.scalar(text("SELECT deleted_at FROM deleted_accounts"))
        retired_at = await connection.scalar(text("SELECT retired_at FROM retired_public_slugs"))
    assert (deleted_at, retired_at) == (RERUN, RERUN)
