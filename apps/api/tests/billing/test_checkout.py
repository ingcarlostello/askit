"""Buying Pro (plan, 8.4c): the checkout, its confirmation when the webhook is
late, and Polar's portal, with a fake Polar (rules, 18)."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.billing.polar import CheckoutStatus, PaymentsError, PolarCheckout
from askit_api.billing.router import get_billing_rules
from askit_api.billing.schemas import PolarSubscription
from askit_api.billing.service import BillingRules
from askit_api.core.legal import DATA_POLICY_VERSION
from askit_api.limits.dependencies import get_now
from tests.billing.conftest import (
    PRO_PRODUCT_ID,
    TESTER,
    FakePayments,
    polar_settings,
    subscription_event,
)
from tests.billing.seed import seed_subscription
from tests.conftest import INTERNAL_SECRET, WEB_ORIGIN, issue_token

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
SETUP = f"{WEB_ORIGIN}/es/pro/setup?checkout_id={{CHECKOUT_ID}}"
PRO = f"{WEB_ORIGIN}/es/pro"
BILLING = f"{WEB_ORIGIN}/es/billing"


def headers(user_id: str = TESTER, *, internal: bool = True) -> dict[str, str]:
    token = issue_token(user_id, claims={"email": "ana@example.com"})
    server = {"X-Internal-Secret": INTERNAL_SECRET, "X-Client-IP": "181.49.12.7"}
    return {"Authorization": f"Bearer {token}", **(server if internal else {})}


# Any: a request body is free-form JSON.
def checkout(**changes: Any) -> dict[str, Any]:
    return {"consent": True, "locale": "es", "success_url": SETUP, "return_url": PRO, **changes}


@pytest.fixture(autouse=True)
def clock(app: FastAPI) -> None:
    app.dependency_overrides[get_now] = lambda: NOW


async def consents(db_engine: AsyncEngine) -> list[tuple[object, ...]]:
    async with db_engine.connect() as connection:
        rows = await connection.execute(
            text("SELECT user_id, email, consent_version, consented_at FROM accounts")
        )
        return [tuple(row) for row in rows]


async def test_only_askits_server_can_start_a_checkout(client: AsyncClient) -> None:
    response = await client.post(
        "/billing/checkout", json=checkout(), headers=headers(internal=False)
    )

    assert response.status_code == 401


async def test_until_billing_opens_only_a_tester_can_buy(
    client: AsyncClient, payments: FakePayments
) -> None:
    response = await client.post("/billing/checkout", json=checkout(), headers=headers("user_ana"))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "BILLING_NOT_OPEN"
    assert payments.checkouts == []


@pytest.mark.parametrize(
    "url",
    [
        "https://evil.example/es/pro",
        "http://localhost:3000.evil.example/es/pro",
        "http://localhost:3000@evil.example/es/pro",
        "https://localhost:3000/es/pro",
        "/es/pro",
    ],
)
async def test_refuses_to_send_the_buyer_anywhere_but_askit(
    client: AsyncClient, payments: FakePayments, url: str
) -> None:
    response = await client.post(
        "/billing/checkout", json=checkout(return_url=url), headers=headers()
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_RETURN_URL"
    assert payments.checkouts == []


async def test_refuses_a_checkout_without_the_consent(client: AsyncClient) -> None:
    response = await client.post(
        "/billing/checkout", json=checkout(consent=False), headers=headers()
    )

    assert response.status_code == 422


@pytest.mark.db
async def test_a_tester_gets_polars_checkout_and_its_consent_is_kept(
    client: AsyncClient, db_engine: AsyncEngine, payments: FakePayments
) -> None:
    response = await client.post("/billing/checkout", json=checkout(), headers=headers())

    assert response.status_code == 200
    assert response.json() == {"url": "https://sandbox.polar.sh/checkout/polar_c_test"}
    [sent] = payments.checkouts
    assert (sent.product_id, sent.user_id, sent.email, sent.ip, sent.locale) == (
        PRO_PRODUCT_ID,
        TESTER,
        "ana@example.com",
        "181.49.12.7",
        "es",
    )
    assert (sent.success_url, sent.return_url) == (SETUP, PRO)
    # The consent, never the email or the IP: the account has no access yet.
    assert await consents(db_engine) == [(TESTER, None, DATA_POLICY_VERSION, NOW)]
    status = await client.get("/billing/status", params={"locale": "es"}, headers=headers())
    assert status.json()["access"] == "pending"


@pytest.mark.db
@pytest.mark.usefixtures("db_engine")
async def test_once_billing_opens_anyone_can_buy(
    app: FastAPI, client: AsyncClient, payments: FakePayments
) -> None:
    rules = BillingRules.from_settings(polar_settings())
    app.dependency_overrides[get_billing_rules] = lambda: replace(rules, is_open=True)

    response = await client.post("/billing/checkout", json=checkout(), headers=headers("user_ana"))

    assert response.status_code == 200
    assert [sent.user_id for sent in payments.checkouts] == ["user_ana"]


@pytest.mark.db
@pytest.mark.parametrize(
    ("status", "ended_at", "code"),
    [
        ("active", None, 409),
        ("past_due", None, 409),
        ("canceled", NOW - timedelta(days=3), 200),
    ],
)
async def test_buys_again_only_once_the_plan_ended(
    client: AsyncClient,
    db_engine: AsyncEngine,
    status: str,
    ended_at: datetime | None,
    code: int,
) -> None:
    async with db_engine.begin() as connection:
        await seed_subscription(
            connection, TESTER, status=status, ended_at=ended_at, past_due_at=ended_at
        )

    response = await client.post("/billing/checkout", json=checkout(), headers=headers())

    assert response.status_code == code


@pytest.mark.db
async def test_polar_down_records_no_consent(
    client: AsyncClient, db_engine: AsyncEngine, payments: FakePayments
) -> None:
    payments.error = PaymentsError("ConnectTimeout")

    response = await client.post("/billing/checkout", json=checkout(), headers=headers())

    assert response.status_code == 500
    assert await consents(db_engine) == []


def paid_checkout(user_id: str = TESTER, status: CheckoutStatus = "succeeded") -> PolarCheckout:
    return PolarCheckout(
        id=uuid4(),
        url="https://sandbox.polar.sh/checkout/polar_c_test",
        status=status,
        external_customer_id=user_id,
        product_id=PRO_PRODUCT_ID,
    )


@pytest.mark.db
async def test_a_late_webhooks_paid_checkout_is_copied_at_once(
    client: AsyncClient, db_engine: AsyncEngine, payments: FakePayments
) -> None:
    payments.checkout = paid_checkout()
    event = subscription_event(external_id=TESTER, modified_at=None)
    # The subscription names its checkout; the paid checkout doesn't name it.
    event["data"]["checkout_id"] = str(payments.checkout.id)
    payments.subscription = PolarSubscription.model_validate(event["data"])

    response = await client.post(
        "/billing/checkout/confirm",
        json={"checkout_id": str(payments.checkout.id)},
        headers=headers(internal=False),
    )

    assert response.json() == {"payment": "paid", "access": "open"}
    async with db_engine.connect() as connection:
        copied = await connection.scalar(text("SELECT user_id FROM subscriptions"))
    assert copied == TESTER


@pytest.mark.parametrize(
    ("status", "payment"),
    [("confirmed", "processing"), ("open", "not_paid"), ("expired", "not_paid")],
)
@pytest.mark.db
@pytest.mark.usefixtures("db_engine")
async def test_a_checkout_not_paid_yet_says_so(
    client: AsyncClient, payments: FakePayments, status: CheckoutStatus, payment: str
) -> None:
    payments.checkout = paid_checkout(status=status)

    response = await client.post(
        "/billing/checkout/confirm",
        json={"checkout_id": str(payments.checkout.id)},
        headers=headers(internal=False),
    )

    assert response.json() == {"payment": payment, "access": "none"}


async def test_another_accounts_checkout_isnt_found(
    client: AsyncClient, payments: FakePayments
) -> None:
    payments.checkout = paid_checkout(user_id="user_someone_else")

    response = await client.post(
        "/billing/checkout/confirm",
        json={"checkout_id": str(payments.checkout.id)},
        headers=headers(internal=False),
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "CHECKOUT_NOT_FOUND"


@pytest.mark.db
async def test_the_portal_opens_for_a_subscriber_and_brings_it_back_to_billing(
    client: AsyncClient, db_engine: AsyncEngine, payments: FakePayments
) -> None:
    async with db_engine.begin() as connection:
        await seed_subscription(connection, TESTER)

    response = await client.post(
        "/billing/portal", json={"return_url": BILLING}, headers=headers(internal=False)
    )

    assert response.status_code == 200
    assert response.json()["url"].startswith("https://sandbox.polar.sh/")
    assert payments.portals == [(TESTER, BILLING)]


@pytest.mark.db
@pytest.mark.usefixtures("db_engine")
async def test_the_portal_needs_a_subscription(client: AsyncClient, payments: FakePayments) -> None:
    response = await client.post(
        "/billing/portal", json={"return_url": BILLING}, headers=headers(internal=False)
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "SUBSCRIPTION_NOT_FOUND"
    assert payments.portals == []


@pytest.mark.db
@pytest.mark.usefixtures("db_engine")
async def test_the_status_says_who_can_buy(client: AsyncClient) -> None:
    tester = await client.get("/billing/status", params={"locale": "es"}, headers=headers())
    other = await client.get(
        "/billing/status", params={"locale": "es"}, headers=headers("user_ana")
    )

    assert (tester.json()["can_subscribe"], other.json()["can_subscribe"]) == (True, False)
