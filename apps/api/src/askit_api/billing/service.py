import logging
from typing import Literal
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.billing import repository
from askit_api.billing.helpers import is_clerk_user_id
from askit_api.billing.repository import SubscriptionCopy
from askit_api.billing.schemas import PolarSubscription

logger = logging.getLogger(__name__)

type WebhookOutcome = Literal[
    "repeated", "ignored", "other_product", "no_clerk_id", "stale", "applied"
]


class PolarWebhookService:
    """Keeps Askit's copy of Polar's subscriptions from its signed webhooks
    (plan, 8.4a). Polar is the source of truth: the copy only follows it."""

    def __init__(self, session: AsyncSession, product_id: UUID) -> None:
        self._session = session
        self._product_id = product_id

    async def handle(
        self, webhook_id: str, event_type: str, subscription: PolarSubscription | None
    ) -> WebhookOutcome:
        """Processes a verified delivery once: a repeated webhook-id changes
        nothing (rules, 8). `subscription` is the one a subscription event
        carries; any other event is only recorded."""
        if not await repository.record_delivery(self._session, webhook_id, event_type):
            outcome: WebhookOutcome = "repeated"
        else:
            outcome = await self._apply(subscription)
            await self._session.commit()
        logger.info(
            "polar_webhook type=%s outcome=%s subscription_id=%s",
            event_type,
            outcome,
            subscription.id if subscription else None,
        )
        return outcome

    async def _apply(self, subscription: PolarSubscription | None) -> WebhookOutcome:
        if subscription is None:
            return "ignored"
        if subscription.product_id != self._product_id:
            return "other_product"
        user_id = subscription.customer.external_id
        if not is_clerk_user_id(user_id):
            return "no_clerk_id"
        is_newer = await repository.save_subscription(
            self._session, _copy_of(subscription, user_id)
        )
        return "applied" if is_newer else "stale"


def _copy_of(subscription: PolarSubscription, user_id: str) -> SubscriptionCopy:
    return SubscriptionCopy(
        id=subscription.id,
        user_id=user_id,
        customer_id=subscription.customer_id,
        product_id=subscription.product_id,
        status=subscription.status,
        current_period_start=subscription.current_period_start,
        current_period_end=subscription.current_period_end,
        cancel_at_period_end=subscription.cancel_at_period_end,
        canceled_at=subscription.canceled_at,
        ends_at=subscription.ends_at,
        ended_at=subscription.ended_at,
        past_due_at=subscription.past_due_at,
        modified_at=subscription.modified_at or subscription.created_at,
    )
