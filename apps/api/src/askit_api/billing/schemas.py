from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, Field, StringConstraints

from askit_api.billing.constants import URL_MAX_LENGTH
from askit_api.core.i18n import Locale

# What an account may use (ADR 0010): the dashboard, link and widget (open);
# a payment on its way (pending); only Billing (limited); the demo (none).
Access = Literal["open", "pending", "limited", "none"]

# What an account's customers' questions count over (plan, 8.4): the calendar
# month in UTC without a subscription (comp), Polar's billing cycle with one.
PeriodKind = Literal["calendar_month", "billing_cycle"]

# The dashboard's look, which the account picks in Account (plan, 8.7) and the
# web sets as data-theme and data-card-shadow. Migration 0015 allows the same.
Theme = Literal["light", "dark", "system"]
CardShadow = Literal["none", "typical", "optimized"]

# Polar's subscription statuses (API 2026-10). Migration 0012 allows the same.
SubscriptionStatus = Literal[
    "incomplete",
    "incomplete_expired",
    "trialing",
    "active",
    "past_due",
    "canceled",
    "unpaid",
    "paused",
    "trial_ended",
]


class WebhookEnvelope(BaseModel):
    """What every Polar delivery carries: its type. The rest of the body is
    read only for the types Askit uses."""

    type: str = Field(min_length=1, max_length=100)


class PolarCustomer(BaseModel):
    # Askit's checkout sets it to the buyer's Clerk user id (8.4c).
    external_id: str | None = None


class PolarSubscription(BaseModel):
    """The fields of Polar's subscription (API 2026-10) that Askit keeps.
    The rest, the customer's email, name and address included, is ignored."""

    id: UUID
    customer_id: UUID
    product_id: UUID
    status: SubscriptionStatus
    current_period_start: AwareDatetime
    current_period_end: AwareDatetime
    cancel_at_period_end: bool
    canceled_at: AwareDatetime | None
    ends_at: AwareDatetime | None
    ended_at: AwareDatetime | None
    # Optional in Polar's schema, unlike the others.
    past_due_at: AwareDatetime | None = None
    created_at: AwareDatetime
    # Empty until the subscription first changes.
    modified_at: AwareDatetime | None
    # The checkout that made it, if one did.
    checkout_id: UUID | None = None
    customer: PolarCustomer


class SubscriptionEvent(BaseModel):
    type: str
    data: PolarSubscription


class SubscriptionOut(BaseModel):
    status: SubscriptionStatus
    current_period_end: datetime
    cancel_at_period_end: bool
    ends_at: datetime | None
    past_due_at: datetime | None
    ended_at: datetime | None


class BillingStatusOut(BaseModel):
    """An account's plan (design 2g). `access` sends the web to the dashboard
    (open), "Setting up your assistant" (pending), the limited dashboard
    (limited) or the demo (none). A comp account has no subscription."""

    access: Access
    is_comp: bool
    # Whether this account may start a checkout now: billing is open, or the
    # account is a tester. False shows "Pro opens soon" (design 2g).
    can_subscribe: bool
    subscription: SubscriptionOut | None
    # After a failed renewal: when the link and the widget stop answering.
    grace_ends_at: datetime | None
    # Once the plan ended, or is canceled for its period's end: until when its
    # data is kept.
    data_kept_until: datetime | None


# The web's page addresses Polar sends the buyer back to; their origin must
# be one of ALLOWED_ORIGINS exactly.
ReturnUrl = Annotated[str, StringConstraints(min_length=1, max_length=URL_MAX_LENGTH)]


class CheckoutRequest(BaseModel):
    # The box for the Pro terms, the data policy and the processing agreement
    # (design 2g): recorded with their version.
    consent: Literal[True]
    locale: Locale
    # Where Polar sends the buyer once paid: "Setting up your assistant",
    # with Polar's {CHECKOUT_ID} placeholder.
    success_url: ReturnUrl
    # Where Polar's back button leads.
    return_url: ReturnUrl


class CheckoutOut(BaseModel):
    # Polar's hosted checkout, for this account only.
    url: str


class CheckoutConfirmRequest(BaseModel):
    checkout_id: UUID


class CheckoutConfirmOut(BaseModel):
    """What "Setting up your assistant" shows: `paid` once the subscription is
    copied, `processing` while the payment is on its way, `not_paid` for a
    checkout that ended without one."""

    payment: Literal["paid", "processing", "not_paid"]
    access: Access


class PortalRequest(BaseModel):
    # Where Polar's portal sends the owner back: Billing.
    return_url: ReturnUrl


class PortalOut(BaseModel):
    # Short-lived: opened at once, never stored.
    url: str
