"""Billing rows for tests, written as the owner role: a subscription as the
webhook would keep it, a checkout's consent as 8.4c records it, and a deleted
account's tombstone."""

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

PERIOD_START = datetime(2026, 11, 10, 9, 0, tzinfo=UTC)
PERIOD_END = datetime(2026, 12, 10, 9, 0, tzinfo=UTC)


async def seed_subscription(
    connection: AsyncConnection,
    user_id: str,
    *,
    status: str = "active",
    ended_at: datetime | None = None,
    past_due_at: datetime | None = None,
) -> None:
    await connection.execute(
        text(
            "INSERT INTO subscriptions (id, user_id, customer_id, product_id, status,"
            " current_period_start, current_period_end, cancel_at_period_end, ended_at,"
            " past_due_at, modified_at) VALUES (:id, :user_id, :customer_id, :product_id,"
            " :status, :start, :end, false, :ended_at, :past_due_at, :start)"
        ),
        {
            "id": uuid4(),
            "user_id": user_id,
            "customer_id": uuid4(),
            "product_id": uuid4(),
            "status": status,
            "start": PERIOD_START,
            "end": PERIOD_END,
            "ended_at": ended_at,
            "past_due_at": past_due_at,
        },
    )


async def seed_tombstone(connection: AsyncConnection, user_id: str) -> None:
    """An account deleted with its data, as the deletion core leaves it."""
    await connection.execute(
        text("INSERT INTO deleted_accounts (user_id) VALUES (:user_id)"), {"user_id": user_id}
    )


async def seed_checkout(connection: AsyncConnection, user_id: str, started_at: datetime) -> None:
    await connection.execute(
        text(
            "INSERT INTO accounts (user_id, consent_version, consented_at)"
            " VALUES (:user_id, '2026-11-23', :started_at)"
        ),
        {"user_id": user_id, "started_at": started_at},
    )
