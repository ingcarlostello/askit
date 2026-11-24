from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, Field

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
    customer: PolarCustomer


class SubscriptionEvent(BaseModel):
    type: str
    data: PolarSubscription
