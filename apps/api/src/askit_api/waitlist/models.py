from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from askit_api.core.db import Base
from askit_api.waitlist.constants import EMAIL_MAX_LENGTH, NAME_MAX_LENGTH


class WaitlistEntry(Base):
    """One person waiting for the launch. No business_id: only the waitlist
    service reaches this table, so it has no RLS policy (rules, 16)."""

    __tablename__ = "waitlist_entries"
    __table_args__ = (
        CheckConstraint("locale IN ('en', 'es')", name="locale"),
        CheckConstraint(
            "business_type IN ('restaurant', 'store', 'services', 'other')",
            name="business_type",
        ),
        CheckConstraint("email = lower(email)", name="email_lowercase"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    name: Mapped[str] = mapped_column(String(NAME_MAX_LENGTH))
    # Stored lowercased, so the same address can't sign up twice.
    email: Mapped[str] = mapped_column(String(EMAIL_MAX_LENGTH), unique=True)
    business_type: Mapped[str | None] = mapped_column(String(20))
    locale: Mapped[str] = mapped_column(String(2))
    # Proof of consent (Ley 1581): when, and to which version of the policy.
    consented_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    policy_version: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    # When the launch email went out (plan, 7k): empty until then. It goes once.
    launch_email_sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
