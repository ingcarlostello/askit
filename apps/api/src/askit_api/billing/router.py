from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.exceptions import HTTPException

from askit_api.billing.constants import (
    MAX_WEBHOOK_BYTES,
    SUBSCRIPTION_EVENT_TYPES,
    WEBHOOK_ID_MAX_LENGTH,
)
from askit_api.billing.exceptions import InvalidWebhookSignatureError, WebhookTooLargeError
from askit_api.billing.schemas import SubscriptionEvent, WebhookEnvelope
from askit_api.billing.service import PolarWebhookService
from askit_api.billing.signature import is_valid_signature, signing_keys
from askit_api.core.config import PolarSettings, Settings, get_settings
from askit_api.core.db import get_session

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
