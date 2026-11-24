from datetime import datetime
from typing import get_args
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from askit_api.billing.constants import USER_ID_MAX_LENGTH, WEBHOOK_ID_MAX_LENGTH
from askit_api.billing.schemas import SubscriptionStatus
from askit_api.core.auth import EMAIL_MAX_LENGTH
from askit_api.core.db import Base

STATUSES = ", ".join(f"'{status}'" for status in get_args(SubscriptionStatus))


class Subscription(Base):
    """Askit's copy of one Polar subscription of the Pro product (plan, 8.4),
    kept from Polar's signed webhooks: Polar is the source of truth. No email,
    name or address. No business_id, so no Row-Level Security: only the
    billing package reaches it (rules, 16)."""

    __tablename__ = "subscriptions"
    __table_args__ = (CheckConstraint(f"status IN ({STATUSES})", name="status_known"),)

    # Polar's ids.
    id: Mapped[UUID] = mapped_column(primary_key=True)
    customer_id: Mapped[UUID]
    product_id: Mapped[UUID]
    # The Clerk account: the external id Askit's checkout gives Polar's customer.
    user_id: Mapped[str] = mapped_column(String(USER_ID_MAX_LENGTH), index=True)
    status: Mapped[str] = mapped_column(String(20))
    current_period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    current_period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    cancel_at_period_end: Mapped[bool]
    canceled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    past_due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Polar's last change to it, or its creation until it's first changed: a
    # late, older state never overwrites a newer one.
    modified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Account(Base):
    """An account that started a checkout or has the dashboard (plan, 8.4): its
    email and language, stored once it has access, and its consent to the Pro
    texts. No business_id, as for Subscription."""

    __tablename__ = "accounts"
    __table_args__ = (
        CheckConstraint("locale IN ('en', 'es')", name="locale"),
        CheckConstraint(
            "(consent_version IS NULL) = (consented_at IS NULL)", name="consent_complete"
        ),
    )

    user_id: Mapped[str] = mapped_column(String(USER_ID_MAX_LENGTH), primary_key=True)
    email: Mapped[str | None] = mapped_column(String(EMAIL_MAX_LENGTH))
    # Set once (8.4b); from 8.7, the account's own setting.
    locale: Mapped[str | None] = mapped_column(String(2))
    consent_version: Mapped[str | None] = mapped_column(String(20))
    # When the account last started a checkout (8.4c).
    consented_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class DeletedAccount(Base):
    """The tombstone of an account deleted with its data (plan, 8.4d): the
    webhook ignores its later events. Purged after DATA_KEPT_FOR. The app role
    reads it; the owner role writes it until 8.7."""

    __tablename__ = "deleted_accounts"

    user_id: Mapped[str] = mapped_column(String(USER_ID_MAX_LENGTH), primary_key=True)
    deleted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ProcessedWebhookEvent(Base):
    """One webhook delivery already processed, by its webhook-id, so a repeated
    one changes nothing (rules, 8). No business_id, as for Subscription."""

    __tablename__ = "processed_webhook_events"

    webhook_id: Mapped[str] = mapped_column(String(WEBHOOK_ID_MAX_LENGTH), primary_key=True)
    event_type: Mapped[str] = mapped_column(String(100))
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
