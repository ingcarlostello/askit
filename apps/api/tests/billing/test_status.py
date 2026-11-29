"""GET /billing/status and the dashboard's gate (plan, 8.4b; ADR 0010): any
signed-in account sees its plan; only one with access gets the dashboard."""

from datetime import UTC, datetime, timedelta

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.limits.dependencies import get_now
from tests.billing.seed import PERIOD_END, seed_checkout, seed_subscription, seed_tombstone
from tests.conftest import issue_token

URL = "/billing/status"
NOW = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)
BUYER = "user_buyer"


def session(user_id: str = BUYER, email: str | None = "ana@example.com") -> dict[str, str]:
    return {"Authorization": f"Bearer {issue_token(user_id, claims={'email': email})}"}


async def status(client: AsyncClient, user_id: str = BUYER, **changes: str) -> dict[str, object]:
    params = {"locale": "es", **changes}
    response = await client.get(URL, params=params, headers=session(user_id))
    assert response.status_code == 200
    body: dict[str, object] = response.json()
    return body


async def accounts(db_engine: AsyncEngine) -> list[tuple[object, ...]]:
    async with db_engine.connect() as connection:
        rows = await connection.execute(text("SELECT user_id, email, locale FROM accounts"))
        return [tuple(row) for row in rows]


@pytest.fixture(autouse=True)
def clock(app: FastAPI) -> None:
    app.dependency_overrides[get_now] = lambda: NOW


async def test_needs_a_session(client: AsyncClient) -> None:
    response = await client.get(URL, params={"locale": "es"})

    assert response.status_code == 401


async def test_needs_the_pages_language(client: AsyncClient) -> None:
    response = await client.get(URL, headers=session())

    assert response.status_code == 422


@pytest.mark.db
async def test_a_comp_account_is_open_and_keeps_its_email_and_language(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    body = await status(client, "user_owner_a")

    assert body == {
        "access": "open",
        "is_comp": True,
        "can_subscribe": False,
        "subscription": None,
        "grace_ends_at": None,
        "data_kept_until": None,
    }
    assert await accounts(db_engine) == [("user_owner_a", "ana@example.com", "es")]


@pytest.mark.db
async def test_a_subscriber_sees_its_plan_and_keeps_its_email(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        await seed_subscription(connection, BUYER)

    body = await status(client)

    assert body["access"] == "open"
    assert body["is_comp"] is False
    assert body["subscription"] == {
        "status": "active",
        "current_period_end": PERIOD_END.isoformat().replace("+00:00", "Z"),
        "cancel_at_period_end": False,
        "ends_at": None,
        "past_due_at": None,
        "ended_at": None,
    }
    assert await accounts(db_engine) == [(BUYER, "ana@example.com", "es")]


@pytest.mark.db
async def test_keeps_the_latest_email_but_only_the_first_language(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    await status(client, "user_owner_a", locale="es")
    response = await client.get(
        URL, params={"locale": "en"}, headers=session("user_owner_a", "ana@new.example.com")
    )

    assert response.status_code == 200
    assert await accounts(db_engine) == [("user_owner_a", "ana@new.example.com", "es")]


@pytest.mark.db
async def test_a_deleted_account_is_refused_and_never_kept_again(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    # Comp, so it would have access: its session outlived its deletion.
    async with db_engine.begin() as connection:
        await seed_tombstone(connection, "user_owner_a")

    response = await client.get(URL, params={"locale": "es"}, headers=session("user_owner_a"))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "ACCOUNT_DELETED"
    assert await accounts(db_engine) == []


@pytest.mark.db
async def test_the_dashboard_never_creates_a_business_for_a_deleted_account(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        await seed_tombstone(connection, "user_owner_a")

    response = await client.get("/businesses/me", headers=session("user_owner_a"))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "ACCOUNT_DELETED"
    async with db_engine.connect() as connection:
        assert await connection.scalar(text("SELECT count(*) FROM businesses")) == 0


@pytest.mark.db
async def test_an_account_that_never_paid_has_no_access_and_leaves_no_trace(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    body = await status(client)

    assert body["access"] == "none"
    assert await accounts(db_engine) == []


@pytest.mark.db
@pytest.mark.parametrize(
    ("started_ago", "access"),
    [(timedelta(minutes=10), "pending"), (timedelta(hours=2), "none")],
)
async def test_a_checkout_waits_an_hour_and_never_keeps_the_email(
    client: AsyncClient, db_engine: AsyncEngine, started_ago: timedelta, access: str
) -> None:
    async with db_engine.begin() as connection:
        await seed_checkout(connection, BUYER, NOW - started_ago)

    body = await status(client)

    assert body["access"] == access
    assert await accounts(db_engine) == [(BUYER, None, None)]


@pytest.mark.db
async def test_an_ended_plan_says_until_when_its_data_is_kept(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    ended_at = NOW - timedelta(days=2)
    async with db_engine.begin() as connection:
        await seed_subscription(connection, BUYER, status="canceled", ended_at=ended_at)

    body = await status(client)

    assert body["access"] == "limited"
    assert body["data_kept_until"] == (ended_at + timedelta(days=30)).isoformat().replace(
        "+00:00", "Z"
    )


@pytest.mark.db
async def test_the_dashboard_opens_to_a_subscriber_and_creates_its_business(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        await seed_subscription(connection, BUYER)

    response = await client.get("/businesses/me", headers=session())

    assert response.status_code == 200
    async with db_engine.connect() as connection:
        owners = (await connection.execute(text("SELECT owner_user_id FROM businesses"))).all()
    assert [tuple(owner) for owner in owners] == [(BUYER,)]


@pytest.mark.db
@pytest.mark.parametrize(
    ("case", "code"),
    [
        ("checkout", "SUBSCRIPTION_PENDING"),
        ("ended", "SUBSCRIPTION_ENDED"),
        ("past_due", "SUBSCRIPTION_ENDED"),
        ("nothing", "DASHBOARD_NOT_AVAILABLE"),
    ],
)
async def test_the_dashboard_turns_away_an_account_without_access_before_any_business(
    client: AsyncClient, db_engine: AsyncEngine, case: str, code: str
) -> None:
    async with db_engine.begin() as connection:
        if case == "checkout":
            await seed_checkout(connection, BUYER, NOW - timedelta(minutes=10))
        if case == "ended":
            await seed_subscription(
                connection, BUYER, status="canceled", ended_at=NOW - timedelta(days=1)
            )
        if case == "past_due":
            # The renewal failed eight days ago: its grace is over.
            await seed_subscription(
                connection, BUYER, status="past_due", past_due_at=NOW - timedelta(days=8)
            )

    response = await client.get("/businesses/me", headers=session())

    assert response.status_code == 403
    assert response.json()["error"]["code"] == code
    async with db_engine.connect() as connection:
        assert await connection.scalar(text("SELECT count(*) FROM businesses")) == 0
