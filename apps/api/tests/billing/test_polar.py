"""The Polar client against a mocked transport: what it sends, and how it
fails. The real sandbox is checked by hand (plan, 8.4c)."""

import json
from uuid import uuid4

import httpx
import pytest
from pydantic import SecretStr

from askit_api.billing.polar import NewCheckout, PaymentsError, PolarPayments
from askit_api.core.config import PolarSettings
from tests.billing.conftest import PRO_PRODUCT_ID

SETTINGS = PolarSettings(
    api_url="https://sandbox-api.polar.sh",
    access_token=SecretStr("polar_oat_test"),
    webhook_secret=SecretStr("whsec_" + "A" * 43 + "="),
    product_id=PRO_PRODUCT_ID,
)
CHECKOUT_ID = uuid4()
NEW = NewCheckout(
    product_id=PRO_PRODUCT_ID,
    user_id="user_tester",
    email="ana@example.com",
    ip="181.49.12.7",
    locale="es",
    success_url="http://localhost:3000/es/pro/setup?checkout_id={CHECKOUT_ID}",
    return_url="http://localhost:3000/es/pro",
)


def checkout_body(status: str = "open") -> dict[str, object]:
    return {
        "id": str(CHECKOUT_ID),
        "url": "https://sandbox.polar.sh/checkout/polar_c_x",
        "status": status,
        "external_customer_id": "user_tester",
        "product_id": str(PRO_PRODUCT_ID),
        "customer_email": "ana@example.com",
    }


def payments(handler: httpx.MockTransport) -> PolarPayments:
    return PolarPayments(httpx.AsyncClient(transport=handler), SETTINGS)


async def test_creates_a_checkout_pinned_to_api_2026_10() -> None:
    sent: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(201, json=checkout_body())

    created = await payments(httpx.MockTransport(handle)).create_checkout(NEW)

    assert created.id == CHECKOUT_ID
    [request] = sent
    assert str(request.url) == "https://sandbox-api.polar.sh/v1/checkouts/"
    assert request.headers["Polar-Version"] == "2026-10"
    assert request.headers["Authorization"] == "Bearer polar_oat_test"
    assert json.loads(request.content) == {
        "products": [str(PRO_PRODUCT_ID)],
        "external_customer_id": "user_tester",
        "customer_email": "ana@example.com",
        "customer_ip_address": "181.49.12.7",
        "locale": "es",
        "success_url": NEW.success_url,
        "return_url": NEW.return_url,
        "allow_trial": False,
    }


async def test_an_unknown_checkout_is_none() -> None:
    client = payments(httpx.MockTransport(lambda request: httpx.Response(404, json={})))

    assert await client.find_checkout(CHECKOUT_ID) is None


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(500, json={}),
        httpx.Response(422, json={"detail": []}),
        httpx.Response(201, json={"unexpected": True}),
    ],
)
async def test_a_refusal_or_an_unexpected_body_is_a_payments_error(
    response: httpx.Response,
) -> None:
    client = payments(httpx.MockTransport(lambda request: response))

    with pytest.raises(PaymentsError):
        await client.create_checkout(NEW)


@pytest.mark.parametrize("status", [204, 404])
async def test_deletes_the_customer_anonymized_or_finds_none_to_delete(status: int) -> None:
    sent: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(status)

    await payments(httpx.MockTransport(handle)).delete_customer("user_tester")

    [request] = sent
    assert request.method == "DELETE"
    assert str(request.url) == (
        "https://sandbox-api.polar.sh/v1/customers/external/user_tester?anonymize=true"
    )


async def test_a_customer_polar_wont_delete_is_a_payments_error() -> None:
    client = payments(httpx.MockTransport(lambda request: httpx.Response(500, json={})))

    with pytest.raises(PaymentsError):
        await client.delete_customer("user_tester")


async def test_polar_unreachable_is_a_payments_error() -> None:
    def handle(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectTimeout("timed out", request=request)

    with pytest.raises(PaymentsError):
        await payments(httpx.MockTransport(handle)).portal_url("user_tester", NEW.return_url)
