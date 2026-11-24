"""POST /billing/webhooks/polar: Polar's signed deliveries keep Askit's copy
of its subscriptions (plan, 8.4a)."""

import json
from datetime import UTC, datetime, timedelta

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.billing.constants import MAX_WEBHOOK_BYTES
from askit_api.main import create_app
from tests.billing.conftest import (
    BUYER,
    CUSTOMER_ID,
    OTHER_PRODUCT_ID,
    PRO_PRODUCT_ID,
    SUBSCRIPTION_ID,
    signed,
    subscription_event,
)
from tests.billing.seed import seed_checkout
from tests.conftest import make_settings

URL = "/billing/webhooks/polar"


async def subscriptions(db_engine: AsyncEngine) -> list[dict[str, object]]:
    async with db_engine.connect() as connection:
        rows = await connection.execute(text("SELECT * FROM subscriptions"))
        return [dict(row) for row in rows.mappings()]


@pytest.fixture
async def buyer(db_engine: AsyncEngine) -> None:
    """The buyer started its checkout through Askit (8.4c), which the webhook
    requires (8.4d)."""
    async with db_engine.begin() as connection:
        await seed_checkout(connection, BUYER, datetime(2026, 11, 24, 9, 58, tzinfo=UTC))


async def deliveries(db_engine: AsyncEngine) -> list[tuple[str, str]]:
    async with db_engine.connect() as connection:
        rows = await connection.execute(
            text("SELECT webhook_id, event_type FROM processed_webhook_events ORDER BY webhook_id")
        )
        return [(row.webhook_id, row.event_type) for row in rows]


async def test_doesnt_exist_without_polars_settings() -> None:
    app = create_app(make_settings())
    body, headers = signed(subscription_event())
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(URL, content=body, headers=headers)

    assert response.status_code == 404


async def test_is_not_in_the_openapi() -> None:
    assert URL not in create_app(make_settings()).openapi()["paths"]


async def test_refuses_a_delivery_without_a_signature(client: AsyncClient) -> None:
    response = await client.post(URL, json=subscription_event())

    assert response.status_code == 403
    assert response.json() == {"error": {"code": "WEBHOOK_SIGNATURE_INVALID", "params": {}}}


async def test_refuses_a_delivery_signed_with_another_secret(client: AsyncClient) -> None:
    body, headers = signed(subscription_event(), secret="whsec_" + "B" * 43 + "=")

    response = await client.post(URL, content=body, headers=headers)

    assert response.status_code == 403


async def test_refuses_a_signed_delivery_replayed_later(client: AsyncClient) -> None:
    body, headers = signed(subscription_event(), at=datetime.now(UTC) - timedelta(minutes=6))

    response = await client.post(URL, content=body, headers=headers)

    assert response.status_code == 403


async def test_refuses_a_body_over_one_mib_before_reading_its_signature(
    client: AsyncClient,
) -> None:
    body, headers = signed(b"x" * (MAX_WEBHOOK_BYTES + 1))

    response = await client.post(URL, content=body, headers=headers)

    assert response.status_code == 413
    assert response.json()["error"]["code"] == "REQUEST_TOO_LARGE"


@pytest.mark.db
@pytest.mark.usefixtures("buyer")
async def test_keeps_a_copy_of_the_subscription_without_personal_data(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    body, headers = signed(subscription_event("subscription.active"))

    response = await client.post(URL, content=body, headers=headers)

    assert response.status_code == 202
    assert response.content == b""
    assert await subscriptions(db_engine) == [
        {
            "id": SUBSCRIPTION_ID,
            "user_id": BUYER,
            "customer_id": CUSTOMER_ID,
            "product_id": PRO_PRODUCT_ID,
            "status": "active",
            "current_period_start": datetime(2026, 11, 24, 9, 59, tzinfo=UTC),
            "current_period_end": datetime(2026, 12, 24, 9, 59, tzinfo=UTC),
            "cancel_at_period_end": False,
            "canceled_at": None,
            "ends_at": None,
            "ended_at": None,
            "past_due_at": None,
            "modified_at": datetime(2026, 11, 24, 10, 0, tzinfo=UTC),
        }
    ]
    assert await deliveries(db_engine) == [("msg_1", "subscription.active")]


@pytest.mark.db
@pytest.mark.usefixtures("buyer")
async def test_a_subscription_never_changed_takes_its_creation_as_its_version(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    body, headers = signed(subscription_event("subscription.created", modified_at=None))

    await client.post(URL, content=body, headers=headers)

    [copy] = await subscriptions(db_engine)
    assert copy["modified_at"] == datetime(2026, 11, 24, 9, 59, tzinfo=UTC)


@pytest.mark.db
@pytest.mark.usefixtures("buyer")
async def test_a_repeated_delivery_changes_nothing(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    first = signed(subscription_event("subscription.active"), webhook_id="msg_1")
    # Same webhook-id with another state: only its first delivery counts.
    again = signed(
        subscription_event(
            "subscription.canceled", status="canceled", modified_at="2026-11-24T11:00:00Z"
        ),
        webhook_id="msg_1",
    )

    responses = [
        await client.post(URL, content=body, headers=headers) for body, headers in (first, again)
    ]

    assert [response.status_code for response in responses] == [202, 202]
    [copy] = await subscriptions(db_engine)
    assert copy["status"] == "active"
    assert await deliveries(db_engine) == [("msg_1", "subscription.active")]


@pytest.mark.db
@pytest.mark.usefixtures("buyer")
async def test_an_older_state_that_arrives_late_never_overwrites_a_newer_one(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    newer = signed(
        subscription_event(
            "subscription.canceled", status="canceled", modified_at="2026-11-24T11:00:00Z"
        ),
        webhook_id="msg_2",
    )
    older = signed(subscription_event("subscription.active"), webhook_id="msg_1")

    for body, headers in (newer, older):
        assert (await client.post(URL, content=body, headers=headers)).status_code == 202

    [copy] = await subscriptions(db_engine)
    assert copy["status"] == "canceled"
    assert copy["cancel_at_period_end"] is True
    assert copy["ends_at"] == datetime(2026, 12, 24, 9, 59, tzinfo=UTC)
    assert await deliveries(db_engine) == [
        ("msg_1", "subscription.active"),
        ("msg_2", "subscription.canceled"),
    ]


@pytest.mark.db
@pytest.mark.usefixtures("buyer")
async def test_a_newer_state_replaces_the_copy(client: AsyncClient, db_engine: AsyncEngine) -> None:
    for webhook_id, event in (
        ("msg_1", subscription_event("subscription.active")),
        (
            "msg_2",
            subscription_event(
                "subscription.canceled", status="canceled", modified_at="2026-11-24T11:00:00Z"
            ),
        ),
    ):
        body, headers = signed(event, webhook_id=webhook_id)
        await client.post(URL, content=body, headers=headers)

    [copy] = await subscriptions(db_engine)
    assert copy["status"] == "canceled"
    assert copy["modified_at"] == datetime(2026, 11, 24, 11, 0, tzinfo=UTC)


@pytest.mark.db
@pytest.mark.parametrize(
    ("case", "event"),
    [
        ("another product", subscription_event(product_id=OTHER_PRODUCT_ID)),
        ("a customer without an external id", subscription_event(external_id=None)),
        ("an external id that isn't a Clerk id", subscription_event(external_id="auth0|123")),
        ("another kind of event", {"type": "order.paid", "data": {"id": "anything"}}),
    ],
)
async def test_any_other_delivery_is_only_recorded(
    client: AsyncClient, db_engine: AsyncEngine, case: str, event: dict[str, object]
) -> None:
    body, headers = signed(event)

    response = await client.post(URL, content=body, headers=headers)

    assert response.status_code == 202
    assert await subscriptions(db_engine) == []
    assert len(await deliveries(db_engine)) == 1


@pytest.mark.db
@pytest.mark.parametrize("is_deleted", [False, True], ids=["never-checked-out", "deleted"])
async def test_an_account_askit_doesnt_know_is_only_recorded(
    client: AsyncClient, db_engine: AsyncEngine, is_deleted: bool
) -> None:
    if is_deleted:
        async with db_engine.begin() as connection:
            await seed_checkout(connection, BUYER, datetime(2026, 11, 24, 9, 58, tzinfo=UTC))
            await connection.execute(
                text("INSERT INTO deleted_accounts (user_id) VALUES (:user)"), {"user": BUYER}
            )
    body, headers = signed(subscription_event("subscription.active"))

    response = await client.post(URL, content=body, headers=headers)

    assert response.status_code == 202
    assert await subscriptions(db_engine) == []
    assert await deliveries(db_engine) == [("msg_1", "subscription.active")]


@pytest.mark.db
async def test_a_signed_delivery_that_breaks_polars_contract_fails_and_isnt_recorded(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    event = subscription_event()
    del event["data"]["current_period_end"]
    body, headers = signed(json.dumps(event).encode())

    response = await client.post(URL, content=body, headers=headers)

    # Polar delivers it again, once the API knows the new shape.
    assert response.status_code == 500
    assert await deliveries(db_engine) == []
