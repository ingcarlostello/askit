from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.exceptions import HTTPException

from askit_api.billing.constants import (
    MAX_WEBHOOK_BYTES,
    SUBSCRIPTION_EVENT_TYPES,
    WEBHOOK_ID_MAX_LENGTH,
)
from askit_api.billing.exceptions import InvalidWebhookSignatureError, WebhookTooLargeError
from askit_api.billing.polar import PaymentsProvider
from askit_api.billing.schemas import (
    BillingStatusOut,
    CheckoutConfirmOut,
    CheckoutConfirmRequest,
    CheckoutOut,
    CheckoutRequest,
    PortalOut,
    PortalRequest,
    SubscriptionEvent,
    WebhookEnvelope,
)
from askit_api.billing.service import (
    BillingRules,
    BillingService,
    CheckoutService,
    PolarWebhookService,
)
from askit_api.billing.signature import is_valid_signature, signing_keys
from askit_api.core.auth import AuthenticatedUser, get_current_user
from askit_api.core.config import PolarSettings, Settings, get_settings
from askit_api.core.db import get_session
from askit_api.core.errors import INVALID_REQUEST, ErrorResponse
from askit_api.core.i18n import Locale
from askit_api.core.security import get_client_ip, require_internal_caller
from askit_api.limits.dependencies import get_now

router = APIRouter(prefix="/billing", tags=["billing"])


def get_polar_settings(settings: Annotated[Settings, Depends(get_settings)]) -> PolarSettings:
    """Polar's settings. Without them billing isn't configured here, and the
    webhook answers 404, as if it didn't exist."""
    if settings.polar is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return settings.polar


@dataclass(frozen=True)
class VerifiedDelivery:
    webhook_id: str
    body: bytes


async def read_verified_delivery(
    request: Request, polar: Annotated[PolarSettings, Depends(get_polar_settings)]
) -> VerifiedDelivery:
    """The delivery's raw body, once its size and Polar's signature are checked
    (rules, 8): nothing is parsed before."""
    length = request.headers.get("content-length", "")
    if length.isdigit() and int(length) > MAX_WEBHOOK_BYTES:
        raise WebhookTooLargeError()
    body = await request.body()
    if len(body) > MAX_WEBHOOK_BYTES:
        raise WebhookTooLargeError()
    webhook_id = request.headers.get("webhook-id", "")
    if not 0 < len(webhook_id) <= WEBHOOK_ID_MAX_LENGTH or not is_valid_signature(
        keys=signing_keys(polar.webhook_secret.get_secret_value()),
        webhook_id=webhook_id,
        timestamp=request.headers.get("webhook-timestamp", ""),
        signatures=request.headers.get("webhook-signature", ""),
        body=body,
        now=datetime.now(UTC),
    ):
        raise InvalidWebhookSignatureError()
    return VerifiedDelivery(webhook_id=webhook_id, body=body)


def get_webhook_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    polar: Annotated[PolarSettings, Depends(get_polar_settings)],
) -> PolarWebhookService:
    return PolarWebhookService(session, polar.product_id)


def get_billing_rules(settings: Annotated[Settings, Depends(get_settings)]) -> BillingRules:
    return BillingRules.from_settings(settings)


def get_billing_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    rules: Annotated[BillingRules, Depends(get_billing_rules)],
) -> BillingService:
    return BillingService(session, rules)


def get_payments(request: Request) -> PaymentsProvider | None:
    """The app's Polar client, or None without Polar's settings (tests replace it)."""
    payments: PaymentsProvider | None = request.app.state.payments
    return payments


def get_checkout_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    billing: Annotated[BillingService, Depends(get_billing_service)],
    payments: Annotated[PaymentsProvider | None, Depends(get_payments)],
    rules: Annotated[BillingRules, Depends(get_billing_rules)],
) -> CheckoutService:
    return CheckoutService(session, billing, payments, rules)


CurrentUser = Annotated[AuthenticatedUser, Depends(get_current_user)]
Checkouts = Annotated[CheckoutService, Depends(get_checkout_service)]
Now = Annotated[datetime, Depends(get_now)]
# Any: FastAPI's `responses` mapping is untyped.
_SIGNED_IN: dict[int | str, dict[str, Any]] = {
    401: {"model": ErrorResponse, "description": "Missing or invalid session token"},
    **INVALID_REQUEST,
}


@router.get(
    "/status",
    responses={**_SIGNED_IN, 403: {"model": ErrorResponse, "description": "ACCOUNT_DELETED"}},
)
async def get_billing_status(
    user: CurrentUser,
    locale: Annotated[Locale, Query()],
    service: Annotated[BillingService, Depends(get_billing_service)],
    now: Now,
) -> BillingStatusOut:
    """The signed-in account's plan and access, for any account: a lapsed one
    can still see it and pay. `locale` is the page's language, kept the first
    time the account has access. An account deleted with its data gets
    ACCOUNT_DELETED, and nothing of it is kept again."""
    return await service.status(user, locale, now)


@router.post(
    "/checkout",
    dependencies=[Depends(require_internal_caller)],
    responses={
        **_SIGNED_IN,
        403: {"model": ErrorResponse, "description": "BILLING_NOT_OPEN"},
        409: {"model": ErrorResponse, "description": "SUBSCRIPTION_ACTIVE"},
        422: {"model": ErrorResponse, "description": "VALIDATION_ERROR, INVALID_RETURN_URL"},
    },
)
async def start_checkout(
    body: CheckoutRequest,
    user: CurrentUser,
    service: Checkouts,
    client_ip: Annotated[str | None, Depends(get_client_ip)],
    now: Now,
) -> CheckoutOut:
    """Polar's hosted checkout of Pro for the signed-in account (design 2g's
    "Continue to payment"). Only askit.site's server calls it, with the
    internal secret, the buyer's session and IP: Polar sets the tax country
    from the IP, which Askit never stores. The consent is recorded with its
    version. Until billing opens, only testers may buy (BILLING_NOT_OPEN)."""
    return await service.start(user, body, client_ip, now)


@router.post(
    "/checkout/confirm",
    responses={
        **_SIGNED_IN,
        403: {"model": ErrorResponse, "description": "BILLING_NOT_OPEN"},
        404: {"model": ErrorResponse, "description": "CHECKOUT_NOT_FOUND"},
    },
)
async def confirm_checkout(
    body: CheckoutConfirmRequest, user: CurrentUser, service: Checkouts, now: Now
) -> CheckoutConfirmOut:
    """ "Setting up your assistant" asks it when the webhook is late: a paid
    checkout of the signed-in account has its subscription copied at once."""
    return await service.confirm(user, body.checkout_id, now)


@router.post(
    "/portal",
    responses={
        **_SIGNED_IN,
        403: {"model": ErrorResponse, "description": "BILLING_NOT_OPEN"},
        404: {"model": ErrorResponse, "description": "SUBSCRIPTION_NOT_FOUND"},
        422: {"model": ErrorResponse, "description": "VALIDATION_ERROR, INVALID_RETURN_URL"},
    },
)
async def open_portal(body: PortalRequest, user: CurrentUser, service: Checkouts) -> PortalOut:
    """Polar's customer portal for the signed-in account's subscription:
    Billing's "Manage billing", "Keep my plan" and "Update payment"."""
    return await service.portal(user, body.return_url)


@router.post(
    "/webhooks/polar",
    status_code=status.HTTP_202_ACCEPTED,
    response_class=Response,
    # Only Polar calls it, with no session and no internal secret: its
    # signature is the proof. The web never does, so it's not in the OpenAPI.
    include_in_schema=False,
)
async def receive_polar_webhook(
    delivery: Annotated[VerifiedDelivery, Depends(read_verified_delivery)],
    service: Annotated[PolarWebhookService, Depends(get_webhook_service)],
) -> Response:
    """Polar's signed deliveries. Every verified one gets 202, repeated and
    ignored ones included, so Polar doesn't send them again. A signed body
    that breaks Polar's contract fails as an unexpected error: Polar retries
    it, and Sentry reports it."""
    envelope = WebhookEnvelope.model_validate_json(delivery.body)
    subscription = (
        SubscriptionEvent.model_validate_json(delivery.body).data
        if envelope.type in SUBSCRIPTION_EVENT_TYPES
        else None
    )
    await service.handle(delivery.webhook_id, envelope.type, subscription)
    return Response(status_code=status.HTTP_202_ACCEPTED)
