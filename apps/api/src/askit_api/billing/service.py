import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Final, Literal, Self
from uuid import UUID

from pydantic import TypeAdapter
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.billing import repository
from askit_api.billing.constants import DEFAULT_CARD_SHADOW, DEFAULT_THEME
from askit_api.billing.exceptions import (
    AccountDeletedError,
    BillingNotOpenError,
    CheckoutNotFoundError,
    InvalidReturnUrlError,
    SubscriptionActiveError,
    SubscriptionNotFoundError,
)
from askit_api.billing.helpers import (
    AccountAccess,
    AccountPreferences,
    SubscriptionCopy,
    account_access,
    is_allowed_return_url,
    is_clerk_user_id,
)
from askit_api.billing.models import Account, Subscription
from askit_api.billing.polar import NewCheckout, PaymentsProvider
from askit_api.billing.schemas import (
    BillingStatusOut,
    CardShadow,
    CheckoutConfirmOut,
    CheckoutOut,
    CheckoutRequest,
    PolarSubscription,
    PortalOut,
    SubscriptionOut,
    SubscriptionStatus,
    Theme,
)
from askit_api.core.auth import AuthenticatedUser
from askit_api.core.config import Settings
from askit_api.core.i18n import Locale
from askit_api.core.legal import DATA_POLICY_VERSION

logger = logging.getLogger(__name__)

STATUS: TypeAdapter[SubscriptionStatus] = TypeAdapter(SubscriptionStatus)
LOCALE: TypeAdapter[Locale] = TypeAdapter(Locale)
THEME: TypeAdapter[Theme] = TypeAdapter(Theme)
CARD_SHADOW: TypeAdapter[CardShadow] = TypeAdapter(CardShadow)

# Account's settings until the account saves its own (migration 0015's
# defaults); its language until then is the page's.
DEFAULT_PREFERENCES: Final = AccountPreferences(
    locale=None, time_zone=None, theme=DEFAULT_THEME, card_shadow=DEFAULT_CARD_SHADOW
)


@dataclass(frozen=True)
class AccountContact:
    email: str
    locale: Locale


@dataclass(frozen=True)
class AccountRecord:
    """What billing keeps of an account, for its export (plan, 8.7d)."""

    account: Account | None
    subscriptions: list[Subscription]


@dataclass(frozen=True)
class BillingRules:
    """What the API's settings say about billing (plan, 8.4)."""

    # DASHBOARD_OWNER_IDS: the dashboard without a subscription.
    comp_ids: frozenset[str]
    # The Pro product, or None when Polar isn't configured here.
    product_id: UUID | None
    # BILLING_ENABLED: anyone may buy. Until then, only BILLING_TESTER_IDS.
    is_open: bool
    tester_ids: frozenset[str]
    # Where Polar may send someone back to.
    allowed_origins: frozenset[str]

    @classmethod
    def from_settings(cls, settings: Settings) -> Self:
        polar = settings.polar
        return cls(
            comp_ids=frozenset(settings.dashboard_owner_ids),
            product_id=None if polar is None else polar.product_id,
            is_open=settings.billing_enabled,
            tester_ids=frozenset(settings.billing_tester_ids),
            allowed_origins=frozenset(settings.allowed_origins),
        )

    def can_subscribe(self, user_id: str) -> bool:
        return self.product_id is not None and (self.is_open or user_id in self.tester_ids)


class BillingService:
    """Each account's access, from Askit's copy of its subscription (plan,
    8.4; ADR 0010)."""

    def __init__(self, session: AsyncSession, rules: BillingRules) -> None:
        self._session = session
        self._rules = rules
        self._comp_ids = rules.comp_ids

    async def access_for(self, user_id: str, now: datetime) -> AccountAccess:
        access, _ = await self._access_and_subscription(user_id, now)
        return access

    async def contact(self, user_id: str) -> AccountContact | None:
        """Where the account's emails go (plan, 8.6b): the email stored once
        it had access, in its language, or English without one. None until the
        account opens its dashboard once."""
        account = await repository.find_account(self._session, user_id)
        if account is None or account.email is None:
            return None
        locale = LOCALE.validate_python(account.locale) if account.locale is not None else "en"
        return AccountContact(email=account.email, locale=locale)

    async def is_deleted(self, user_id: str) -> bool:
        """Whether the account was deleted with its data (8.4d's tombstone)."""
        return await repository.is_deleted_account(self._session, user_id)

    async def account_record(self, user_id: str) -> AccountRecord:
        return AccountRecord(
            account=await repository.find_account(self._session, user_id),
            subscriptions=await repository.list_subscriptions(self._session, user_id),
        )

    async def preferences(self, user_id: str) -> AccountPreferences:
        """The account's settings from Account (plan, 8.7), or the defaults
        while it saved none. Reading them writes nothing."""
        account = await repository.find_account(self._session, user_id)
        if account is None:
            return DEFAULT_PREFERENCES
        return AccountPreferences(
            locale=None if account.locale is None else LOCALE.validate_python(account.locale),
            time_zone=account.time_zone,
            theme=THEME.validate_python(account.theme),
            card_shadow=CARD_SHADOW.validate_python(account.card_shadow),
        )

    async def save_preferences(self, user_id: str, preferences: AccountPreferences) -> None:
        """Keeps the account's settings. From then on its language is the one
        the dashboard and the emails use: status() no longer sets it."""
        await repository.save_preferences(self._session, user_id, preferences)
        await self._session.commit()

    async def status(
        self, user: AuthenticatedUser, locale: Locale, now: datetime
    ) -> BillingStatusOut:
        """The account's plan, for Billing and for the web's routing. Once the
        account has access, it also keeps its email and, the first time, its
        language (8.6's warnings): an abandoned checkout leaves no email.
        Raises AccountDeletedError for an account deleted with its data, whose
        row must not come back (plan, 8.7)."""
        if await self.is_deleted(user.user_id):
            raise AccountDeletedError()
        access, subscription = await self._access_and_subscription(user.user_id, now)
        if access.state == "open" and user.email is not None:
            await repository.save_contact(self._session, user.user_id, user.email, locale)
            await self._session.commit()
        return BillingStatusOut(
            access=access.state,
            is_comp=user.user_id in self._comp_ids,
            can_subscribe=self._rules.can_subscribe(user.user_id),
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


async def forget_customer(payments: PaymentsProvider | None, user_id: str) -> None:
    """Deletes the account's Polar customer, anonymized, which cancels its plan
    at once so nothing is charged again (plan, 8.7e1). The first step of
    deleting an account: a failure stops it before anything of Askit's goes.
    Without Polar's settings, billing isn't configured here."""
    if payments is None:
        logger.warning("polar_customer_kept reason=not_configured")
        return
    await payments.delete_customer(user_id)
    logger.info("polar_customer_deleted")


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
    "repeated", "ignored", "other_product", "no_clerk_id", "unknown_account", "stale", "applied"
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
        # Only accounts that started a checkout through Askit, and never one
        # deleted since: its subscription ends in Polar after it (plan, 8.4d).
        if not await repository.is_known_account(self._session, user_id):
            return "unknown_account"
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


class CheckoutService:
    """Buying Pro in Polar's hosted checkout, confirming it, and Polar's portal
    (plan, 8.4c). `payments` is None when Polar isn't configured here."""

    def __init__(
        self,
        session: AsyncSession,
        billing: BillingService,
        payments: PaymentsProvider | None,
        rules: BillingRules,
    ) -> None:
        self._session = session
        self._billing = billing
        self._payments = payments
        self._rules = rules

    async def start(
        self,
        user: AuthenticatedUser,
        request: CheckoutRequest,
        client_ip: str | None,
        now: datetime,
    ) -> CheckoutOut:
        """A checkout of Pro tied to the account's Clerk id, with its consent
        recorded. Raises BillingNotOpenError, InvalidReturnUrlError and
        SubscriptionActiveError: an account with the dashboard, or whose
        subscription is still alive, doesn't buy again. After a plan ended or
        an abandoned checkout, it may."""
        payments, product_id = self._open_for(user)
        self._check_return_urls(request.success_url, request.return_url)
        access = await self._billing.access_for(user.user_id, now)
        if access.state == "open" or (access.state == "limited" and access.data_kept_until is None):
            raise SubscriptionActiveError()
        checkout = await payments.create_checkout(
            NewCheckout(
                product_id=product_id,
                user_id=user.user_id,
                email=user.email,
                ip=client_ip,
                locale=request.locale,
                success_url=request.success_url,
                return_url=request.return_url,
            )
        )
        await repository.save_consent(self._session, user.user_id, DATA_POLICY_VERSION, now)
        await self._session.commit()
        logger.info("checkout_started checkout_id=%s", checkout.id)
        return CheckoutOut(url=checkout.url)

    async def confirm(
        self, user: AuthenticatedUser, checkout_id: UUID, now: datetime
    ) -> CheckoutConfirmOut:
        """Copies the account's paid checkout's subscription when its webhook
        is late, through the same save, so the newest state still wins.
        Raises CheckoutNotFoundError for a checkout of another account."""
        payments = self._payments
        if payments is None:
            raise BillingNotOpenError()
        checkout = await payments.find_checkout(checkout_id)
        if checkout is None or checkout.external_customer_id != user.user_id:
            raise CheckoutNotFoundError()
        if checkout.status == "succeeded":
            subscription = await payments.find_checkout_subscription(checkout.id, user.user_id)
            if (
                subscription is not None
                and subscription.product_id == self._rules.product_id
                and subscription.customer.external_id == user.user_id
            ):
                await repository.save_subscription(
                    self._session, _copy_of(subscription, user.user_id)
                )
                await self._session.commit()
        access = await self._billing.access_for(user.user_id, now)
        payment: Literal["paid", "processing", "not_paid"] = (
            "paid"
            if checkout.status == "succeeded"
            else "processing"
            if checkout.status == "confirmed"
            else "not_paid"
        )
        return CheckoutConfirmOut(payment=payment, access=access.state)

    async def portal(self, user: AuthenticatedUser, return_url: str) -> PortalOut:
        """Polar's portal for the account's subscription: receipts, the card,
        canceling and keeping the plan. Raises SubscriptionNotFoundError for an
        account that never subscribed, a comp one included."""
        payments = self._payments
        if payments is None:
            raise BillingNotOpenError()
        self._check_return_urls(return_url)
        if await repository.find_latest_subscription(self._session, user.user_id) is None:
            raise SubscriptionNotFoundError()
        return PortalOut(url=await payments.portal_url(user.user_id, return_url))

    def _open_for(self, user: AuthenticatedUser) -> tuple[PaymentsProvider, UUID]:
        payments, product_id = self._payments, self._rules.product_id
        if payments is None or product_id is None or not self._rules.can_subscribe(user.user_id):
            raise BillingNotOpenError()
        return payments, product_id

    def _check_return_urls(self, *urls: str) -> None:
        if not all(is_allowed_return_url(url, self._rules.allowed_origins) for url in urls):
            raise InvalidReturnUrlError()
