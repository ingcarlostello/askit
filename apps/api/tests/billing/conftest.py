import base64
import hashlib
import hmac
import json
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi import FastAPI
from pydantic import SecretStr

from askit_api.billing.polar import NewCheckout, PaymentsError, PolarCheckout
from askit_api.billing.router import get_payments
from askit_api.billing.schemas import PolarSubscription
from askit_api.core.auth import get_signing_key_source
from askit_api.core.config import Settings
from askit_api.main import create_app
from tests.conftest import TEST_APP_DATABASE_URL, StaticSigningKeySource, make_settings

# Stands in for the endpoint secret Polar generates (Standard Webhooks).
POLAR_SECRET = "whsec_" + base64.b64encode(b"askit-test-polar-webhook-key-32b").decode()
PRO_PRODUCT_ID = UUID("0b9e2c4a-6f1d-4e8b-9a7c-3d5f1e2a4b6c")
OTHER_PRODUCT_ID = UUID("5c7d9e1f-2a3b-4c5d-8e6f-7a8b9c0d1e2f")
SUBSCRIPTION_ID = UUID("1027c4d1-c386-4bc4-8d61-3e30d8f16adf")
CUSTOMER_ID = UUID("7ce42c82-1807-4e8c-b5bf-992dc9e9c616")
BUYER = "user_buyer"


TESTER = "user_tester"


def polar_settings(database_url: str | None = None) -> Settings:
    """The test settings with Polar's four set, as the environment gives them,
    billing closed, and one tester."""
    return Settings(
        **{
            **make_settings(database_url).model_dump(),
            "polar_api_url": "https://sandbox-api.polar.sh",
            "polar_access_token": SecretStr("polar_oat_test"),
            "polar_webhook_secret": SecretStr(POLAR_SECRET),
            "polar_product_id": PRO_PRODUCT_ID,
            "billing_tester_ids": [TESTER],
        }
    )


class FakePayments:
    """Stands in for Polar (rules, 18): records each call, and answers with
    what a test sets."""

    def __init__(self) -> None:
        self.checkouts: list[NewCheckout] = []
        self.portals: list[tuple[str, str]] = []
        # The accounts whose customer was deleted, in order.
        self.deleted_customers: list[str] = []
        self.checkout: PolarCheckout | None = None
        self.subscription: PolarSubscription | None = None
        # Set by a test: raised by every call, as if Polar were down.
        self.error: PaymentsError | None = None

    async def create_checkout(self, checkout: NewCheckout) -> PolarCheckout:
        self._fail_if_set()
        self.checkouts.append(checkout)
        return PolarCheckout(
            id=uuid4(),
            url="https://sandbox.polar.sh/checkout/polar_c_test",
            status="open",
            external_customer_id=checkout.user_id,
            product_id=checkout.product_id,
        )

    async def find_checkout(self, checkout_id: UUID) -> PolarCheckout | None:
        self._fail_if_set()
        return self.checkout if self.checkout and self.checkout.id == checkout_id else None

    async def find_checkout_subscription(
        self, checkout_id: UUID, user_id: str
    ) -> PolarSubscription | None:
        self._fail_if_set()
        subscription = self.subscription
        is_match = (
            subscription is not None
            and subscription.checkout_id == checkout_id
            and subscription.customer.external_id == user_id
        )
        return subscription if is_match else None

    async def portal_url(self, user_id: str, return_url: str) -> str:
        self._fail_if_set()
        self.portals.append((user_id, return_url))
        return "https://sandbox.polar.sh/askit/portal?customer_session_token=test"

    async def delete_customer(self, user_id: str) -> None:
        self._fail_if_set()
        self.deleted_customers.append(user_id)

    def _fail_if_set(self) -> None:
        if self.error is not None:
            raise self.error


@pytest.fixture
def payments() -> FakePayments:
    return FakePayments()


@pytest.fixture
async def app(payments: FakePayments) -> AsyncIterator[FastAPI]:
    app = create_app(polar_settings(TEST_APP_DATABASE_URL))
    app.dependency_overrides[get_signing_key_source] = StaticSigningKeySource
    app.dependency_overrides[get_payments] = lambda: payments
    async with app.router.lifespan_context(app):
        yield app


# Any: a webhook payload is free-form JSON.
def subscription_event(
    event_type: str = "subscription.updated",
    *,
    status: str = "active",
    modified_at: str | None = "2026-11-24T10:00:00Z",
    product_id: UUID = PRO_PRODUCT_ID,
    external_id: str | None = BUYER,
) -> dict[str, Any]:
    """A delivery shaped like Polar's (API 2026-10), personal data included."""
    return {
        "type": event_type,
        "timestamp": "2026-11-24T10:00:01Z",
        "api_version": "2026-10",
        "data": {
            "id": str(SUBSCRIPTION_ID),
            "created_at": "2026-11-24T09:59:00Z",
            "modified_at": modified_at,
            "amount": 1999,
            "currency": "usd",
            "recurring_interval": "month",
            "status": status,
            "current_period_start": "2026-11-24T09:59:00Z",
            "current_period_end": "2026-12-24T09:59:00Z",
            "cancel_at_period_end": status == "canceled",
            "canceled_at": "2026-11-24T10:00:00Z" if status == "canceled" else None,
            "started_at": "2026-11-24T09:59:00Z",
            "ends_at": "2026-12-24T09:59:00Z" if status == "canceled" else None,
            "ended_at": None,
            "past_due_at": None,
            "customer_id": str(CUSTOMER_ID),
            "product_id": str(product_id),
            "customer": {
                "id": str(CUSTOMER_ID),
                "external_id": external_id,
                "email": "ana@example.com",
                "name": "Ana Gómez",
                "billing_address": {"country": "CO"},
            },
            "metadata": {},
        },
    }


def signed(
    payload: dict[str, Any] | bytes,
    *,
    webhook_id: str = "msg_1",
    at: datetime | None = None,
    secret: str = POLAR_SECRET,
) -> tuple[bytes, dict[str, str]]:
    """The body and headers of a delivery signed as Standard Webhooks says."""
    body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
    timestamp = str(int((at or datetime.now(UTC)).timestamp()))
    key = base64.b64decode(secret.removeprefix("whsec_"))
    digest = hmac.new(key, f"{webhook_id}.{timestamp}.".encode() + body, hashlib.sha256)
    return body, {
        "content-type": "application/json",
        "webhook-id": webhook_id,
        "webhook-timestamp": timestamp,
        "webhook-signature": "v1," + base64.b64encode(digest.digest()).decode(),
    }
