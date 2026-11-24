import base64
import hashlib
import hmac
import json
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

import pytest
from fastapi import FastAPI
from pydantic import SecretStr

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


def polar_settings(database_url: str | None = None) -> Settings:
    """The test settings with Polar's four set, as the environment gives them."""
    return Settings(
        **{
            **make_settings(database_url).model_dump(),
            "polar_api_url": "https://sandbox-api.polar.sh",
            "polar_access_token": SecretStr("polar_oat_test"),
            "polar_webhook_secret": SecretStr(POLAR_SECRET),
            "polar_product_id": PRO_PRODUCT_ID,
        }
    )


@pytest.fixture
async def app() -> AsyncIterator[FastAPI]:
    app = create_app(polar_settings(TEST_APP_DATABASE_URL))
    app.dependency_overrides[get_signing_key_source] = StaticSigningKeySource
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
