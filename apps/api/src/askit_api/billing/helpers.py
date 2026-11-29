"""Billing's rules in time (rules, 9 and 14): pure, with "now" as a parameter."""

import re
from collections.abc import Collection
from dataclasses import dataclass, replace
from datetime import datetime
from typing import TypeGuard
from urllib.parse import urlsplit
from uuid import UUID

from askit_api.billing.constants import (
    CHECKOUT_WAIT,
    DATA_KEPT_FOR,
    PAYMENT_GRACE,
    USER_ID_MAX_LENGTH,
)
from askit_api.billing.schemas import Access, CardShadow, PeriodKind, Theme
from askit_api.core.config import CLERK_USER_ID_PATTERN
from askit_api.core.i18n import Locale
from askit_api.limits.helpers import Period, utc_month


def is_allowed_return_url(url: str, allowed_origins: Collection[str]) -> bool:
    """Whether Polar may send someone back to `url`: its origin is one of the
    API's allowed origins exactly, so a checkout never leads off askit.site."""
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}" in allowed_origins


def is_clerk_user_id(value: str | None) -> TypeGuard[str]:
    """Whether a Polar customer's external id is a Clerk user id, as Askit's
    checkout sets it. Any other customer isn't one of Askit's accounts."""
    return (
        value is not None
        and len(value) <= USER_ID_MAX_LENGTH
        and re.fullmatch(CLERK_USER_ID_PATTERN, value) is not None
    )


@dataclass(frozen=True)
class SubscriptionCopy:
    """Askit's copy of one Polar subscription (migration 0012)."""

    id: UUID
    user_id: str
    customer_id: UUID
    product_id: UUID
    status: str
    current_period_start: datetime
    current_period_end: datetime
    cancel_at_period_end: bool
    canceled_at: datetime | None
    ends_at: datetime | None
    ended_at: datetime | None
    past_due_at: datetime | None
    modified_at: datetime


@dataclass(frozen=True)
class AccountPreferences:
    """The account's own settings from Account (plan, 8.7), on its accounts
    row: its language, which the dashboard and the emails follow; its time
    zone, an IANA name, or None for automatic (the browser's); and the
    dashboard's look."""

    locale: Locale | None
    time_zone: str | None
    theme: Theme
    card_shadow: CardShadow


@dataclass(frozen=True)
class AccountAccess:
    """What an account may use now (plan, 8.4; ADR 0010)."""

    state: Access
    # What its customers' questions count over: Polar's period with a
    # subscription, the calendar month in UTC without one. Never empty.
    period: Period
    # After a failed renewal: when the link and the widget stop answering.
    grace_ends_at: datetime | None = None
    # Once the plan ended, or is canceled for its period's end: until when its
    # data is kept.
    data_kept_until: datetime | None = None
    period_kind: PeriodKind = "billing_cycle"

    @property
    def ends_with_its_period(self) -> bool:
        """Open, but canceled for its period's end: no period follows (Usage)."""
        return self.state == "open" and self.data_kept_until is not None


def account_access(
    *,
    is_comp: bool,
    subscription: SubscriptionCopy | None,
    checkout_started_at: datetime | None,
    now: datetime,
) -> AccountAccess:
    """Comp is always open. Otherwise the newest subscription decides, unless
    a checkout started in the last hour has no subscription from it yet: the
    payment is on its way."""
    if is_comp:
        return AccountAccess("open", utc_month(now), period_kind="calendar_month")
    access = (
        AccountAccess("none", utc_month(now), period_kind="calendar_month")
        if subscription is None
        else _subscription_access(subscription, now)
    )
    if access.state != "open" and _is_paying(subscription, checkout_started_at, now):
        return replace(access, state="pending")
    return access


def _is_paying(
    subscription: SubscriptionCopy | None, checkout_started_at: datetime | None, now: datetime
) -> bool:
    if checkout_started_at is None or now - checkout_started_at >= CHECKOUT_WAIT:
        return False
    return subscription is None or subscription.current_period_start < checkout_started_at


def _subscription_access(subscription: SubscriptionCopy, now: datetime) -> AccountAccess:
    period = _current_period(subscription, now)
    status = subscription.status
    if status == "incomplete_expired":
        # Never paid: there's no data to keep.
        return AccountAccess("none", period)
    ended_at = _ended_at(subscription, now)
    if ended_at is not None:
        kept_until = ended_at + DATA_KEPT_FOR
        state: Access = "limited" if now < kept_until else "none"
        return AccountAccess(state, period, data_kept_until=kept_until)
    if status in ("active", "trialing"):
        return AccountAccess("open", period, data_kept_until=_kept_after_its_end(subscription))
    if status == "past_due":
        failed_at = subscription.past_due_at or subscription.current_period_start
        grace_ends_at = failed_at + PAYMENT_GRACE
        state = "open" if now < grace_ends_at else "limited"
        return AccountAccess(state, period, grace_ends_at=grace_ends_at)
    if status == "incomplete":
        return AccountAccess("pending", period)
    # Unpaid or paused: billing stopped, and the data stays.
    return AccountAccess("limited", period)


def _kept_after_its_end(subscription: SubscriptionCopy) -> datetime | None:
    """A plan canceled for its period's end: until when its data will be kept,
    so Billing says it before the end comes (design 2g)."""
    if subscription.cancel_at_period_end and subscription.ends_at is not None:
        return subscription.ends_at + DATA_KEPT_FOR
    return None


def _ended_at(subscription: SubscriptionCopy, now: datetime) -> datetime | None:
    """When the plan ended: Polar's end, or a cancellation's end of period once
    it passed, before its webhook arrives."""
    if subscription.ended_at is not None:
        return subscription.ended_at
    if subscription.status in ("canceled", "trial_ended"):
        return subscription.ends_at or subscription.modified_at
    ends_at = subscription.ends_at
    if subscription.cancel_at_period_end and ends_at is not None and now >= ends_at:
        return ends_at
    return None


def _current_period(subscription: SubscriptionCopy, now: datetime) -> Period:
    """Polar's current period. Once it passed and the renewal hasn't arrived by
    webhook, the next one of the same length, so the count starts where
    Polar's next period will."""
    start, end = subscription.current_period_start, subscription.current_period_end
    length = end - start
    if now < end or length.total_seconds() <= 0:
        return Period(start, end)
    passed = (now - end) // length + 1
    return Period(start + passed * length, end + passed * length)
