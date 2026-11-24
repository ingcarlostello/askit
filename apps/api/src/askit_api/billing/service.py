import logging
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import TypeAdapter
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.billing import repository
from askit_api.billing.helpers import (
    AccountAccess,
    SubscriptionCopy,
    account_access,
    is_clerk_user_id,
)
from askit_api.billing.schemas import (
    BillingStatusOut,
    PolarSubscription,
    SubscriptionOut,
    SubscriptionStatus,
)
from askit_api.core.auth import AuthenticatedUser
from askit_api.core.i18n import Locale

logger = logging.getLogger(__name__)

STATUS: TypeAdapter[SubscriptionStatus] = TypeAdapter(SubscriptionStatus)


class BillingService:
    """Each account's access, from Askit's copy of its subscription (plan,
    8.4; ADR 0010). `comp_ids` are DASHBOARD_OWNER_IDS: the dashboard without
    a subscription."""

    def __init__(self, session: AsyncSession, comp_ids: frozenset[str]) -> None:
        self._session = session
        self._comp_ids = comp_ids

    async def access_for(self, user_id: str, now: datetime) -> AccountAccess:
        access, _ = await self._access_and_subscription(user_id, now)
        return access

    async def status(
        self, user: AuthenticatedUser, locale: Locale, now: datetime
    ) -> BillingStatusOut:
        """The account's plan, for Billing and for the web's routing. Once the
        account has access, it also keeps its email and, the first time, its
        language (8.6's warnings): an abandoned checkout leaves no email."""
        access, subscription = await self._access_and_subscription(user.user_id, now)
        if access.state == "open" and user.email is not None:
            await repository.save_contact(self._session, user.user_id, user.email, locale)
            await self._session.commit()
        return BillingStatusOut(
            access=access.state,
            is_comp=user.user_id in self._comp_ids,
            subscription=None if subscription is None else _subscription_out(subscription),
            grace_ends_at=access.grace_ends_at,
            data_kept_until=access.data_kept_until,
        )

    async def _access_and_subscription(
        self, user_id: str, now: datetime
    ) -> tuple[AccountAccess, SubscriptionCopy | None]:
        if user_id in self._comp_ids:
            comp = account_access(
                is_comp=True, subscription=None, checkout_started_at=None, now=now
            )
            return comp, None
        subscription = await repository.find_latest_subscription(self._session, user_id)
        checkout_started_at = await repository.find_checkout_started_at(self._session, user_id)
        access = account_access(
            is_comp=False,
            subscription=subscription,
            checkout_started_at=checkout_started_at,
            now=now,
        )
        return access, subscription


def _subscription_out(subscription: SubscriptionCopy) -> SubscriptionOut:
    return SubscriptionOut(
        status=STATUS.validate_python(subscription.status),
        current_period_end=subscription.current_period_end,
        cancel_at_period_end=subscription.cancel_at_period_end,
        ends_at=subscription.ends_at,
        past_due_at=subscription.past_due_at,
        ended_at=subscription.ended_at,
    )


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
