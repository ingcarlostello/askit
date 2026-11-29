"""Polar's API: the only module that calls it (rules, 8), pinned to API version
2026-10 (plan, 8.4c). The rest of the code depends on PaymentsProvider."""

import logging
from dataclasses import dataclass
from typing import Final, Literal, Protocol
from urllib.parse import quote
from uuid import UUID

import httpx
from pydantic import BaseModel, ValidationError

from askit_api.billing.schemas import PolarSubscription
from askit_api.core.config import PolarSettings
from askit_api.core.i18n import Locale

logger = logging.getLogger(__name__)

API_VERSION: Final = "2026-10"
TIMEOUT_SECONDS: Final = 10.0
SUBSCRIPTIONS_PAGE: Final = 100


class PaymentsError(Exception):
    """Polar couldn't be reached or refused a call that should work: an
    outage or a contract change, never the buyer's doing (rules, 15)."""


@dataclass(frozen=True)
class NewCheckout:
    product_id: UUID
    # The Clerk user id, as Polar's customer's external id.
    user_id: str
    # Prefills the checkout; Polar's customer keeps the one the buyer confirms.
    email: str | None
    # Polar sets the tax country from it. Askit never stores it.
    ip: str | None
    locale: Locale
    success_url: str
    return_url: str


CheckoutStatus = Literal["open", "expired", "confirmed", "succeeded", "failed"]


class PolarCheckout(BaseModel):
    """The fields of Polar's checkout (API 2026-10) that Askit reads."""

    id: UUID
    url: str
    status: CheckoutStatus
    external_customer_id: str | None
    product_id: UUID | None


class PolarPortal(BaseModel):
    customer_portal_url: str


class PolarSubscriptionPage(BaseModel):
    items: list[PolarSubscription]


class PaymentsProvider(Protocol):
    async def create_checkout(self, checkout: NewCheckout) -> PolarCheckout: ...
    async def find_checkout(self, checkout_id: UUID) -> PolarCheckout | None: ...
    async def find_checkout_subscription(
        self, checkout_id: UUID, user_id: str
    ) -> PolarSubscription | None: ...
    async def portal_url(self, user_id: str, return_url: str) -> str: ...
    async def delete_customer(self, user_id: str) -> None: ...


class PolarPayments:
    def __init__(self, http: httpx.AsyncClient, settings: PolarSettings) -> None:
        self._http = http
        self._base_url = settings.api_url.rstrip("/")
        self._headers = {
            "Authorization": f"Bearer {settings.access_token.get_secret_value()}",
            "Polar-Version": API_VERSION,
            "Accept": "application/json",
        }

    async def create_checkout(self, checkout: NewCheckout) -> PolarCheckout:
        response = await self._request(
            "POST",
            "/v1/checkouts/",
            {
                "products": [str(checkout.product_id)],
                "external_customer_id": checkout.user_id,
                "customer_email": checkout.email,
                "customer_ip_address": checkout.ip,
                "locale": checkout.locale,
                "success_url": checkout.success_url,
                "return_url": checkout.return_url,
                "allow_trial": False,
            },
        )
        return _parsed(PolarCheckout, response, expected=201)

    async def find_checkout(self, checkout_id: UUID) -> PolarCheckout | None:
        response = await self._request("GET", f"/v1/checkouts/{checkout_id}")
        if response.status_code == httpx.codes.NOT_FOUND:
            return None
        return _parsed(PolarCheckout, response, expected=200)

    async def find_checkout_subscription(
        self, checkout_id: UUID, user_id: str
    ) -> PolarSubscription | None:
        """The subscription a paid checkout made: a paid checkout doesn't name
        it (seen in the sandbox, 8.4c), but the subscription names its
        checkout. One account has few, so the newest page is enough."""
        response = await self._request(
            "GET",
            "/v1/subscriptions/",
            params={"external_customer_id": user_id, "limit": SUBSCRIPTIONS_PAGE},
        )
        page = _parsed(PolarSubscriptionPage, response, expected=200)
        return next((item for item in page.items if item.checkout_id == checkout_id), None)

    async def portal_url(self, user_id: str, return_url: str) -> str:
        response = await self._request(
            "POST",
            "/v1/customer-sessions/",
            {"external_customer_id": user_id, "return_url": return_url},
        )
        return _parsed(PolarPortal, response, expected=201).customer_portal_url

    async def delete_customer(self, user_id: str) -> None:
        """Deletes the account's Polar customer, which cancels its subscription
        at once, and anonymizes its personal data (plan, 8.7e1). Polar keeps
        its orders, for taxes. An account that never bought has no customer:
        nothing to delete."""
        response = await self._request(
            "DELETE",
            f"/v1/customers/external/{quote(user_id, safe='')}",
            params={"anonymize": "true"},
        )
        if response.status_code not in (httpx.codes.NO_CONTENT, httpx.codes.NOT_FOUND):
            logger.warning(
                "polar_refused path=/v1/customers/external status=%s", response.status_code
            )
            raise PaymentsError(f"status {response.status_code}")

    async def _request(
        self,
        method: str,
        path: str,
        body: dict[str, object] | None = None,
        *,
        params: dict[str, str | int] | None = None,
    ) -> httpx.Response:
        try:
            return await self._http.request(
                method,
                self._base_url + path,
                headers=self._headers,
                json=body,
                params=params,
                timeout=TIMEOUT_SECONDS,
            )
        except httpx.HTTPError as error:
            # The error's text can carry the URL: only its type is kept.
            logger.warning("polar_unreachable path=%s error=%s", path, type(error).__name__)
            raise PaymentsError(type(error).__name__) from None


def _parsed[Model: BaseModel](model: type[Model], response: httpx.Response, expected: int) -> Model:
    if response.status_code != expected:
        logger.warning(
            "polar_refused path=%s status=%s", response.request.url.path, response.status_code
        )
        raise PaymentsError(f"status {response.status_code}")
    try:
        return model.model_validate_json(response.content)
    except ValidationError:
        # Nothing of the body: it carries a customer's data (rules, 16).
        logger.warning("polar_unexpected_body path=%s", response.request.url.path)
        raise PaymentsError("unexpected body") from None
