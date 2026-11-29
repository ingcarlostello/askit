from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from askit_api.businesses.constants import (
    DEMO_SLUG_MAX_LENGTH,
    DEMO_SLUG_PATTERN,
    OWNER_USER_ID_MAX_LENGTH,
    PUBLIC_KEY_LENGTH,
    PUBLIC_KEY_PATTERN,
    PUBLIC_SLUG_MAX_LENGTH,
    PUBLIC_SLUG_MIN_LENGTH,
    PUBLIC_SLUG_PATTERN,
)
from askit_api.core.db import Base


class Business(Base):
    """The owner's business: one per Clerk account in the MVP (plan, Phase 4).

    Its id is the business_id of everything it owns. Only the businesses
    service reaches this table (rules, 16). Row-Level Security (migration 0011)
    lets the app role find and create any business, and update only its bound
    business's link address, while it has none. From migration 0015 it also
    deletes its bound business, never a demo one, for Account (plan, 8.7).
    """

    __tablename__ = "businesses"
    __table_args__ = (
        CheckConstraint(f"public_key ~ '{PUBLIC_KEY_PATTERN}'", name="public_key_format"),
        CheckConstraint(f"demo_slug ~ '{DEMO_SLUG_PATTERN}'", name="demo_slug_format"),
        CheckConstraint(
            f"public_slug ~ '{PUBLIC_SLUG_PATTERN}'"
            f" AND char_length(public_slug) >= {PUBLIC_SLUG_MIN_LENGTH}",
            name="public_slug_format",
        ),
        # A demo business never gets a link (plan, Phase 8).
        CheckConstraint(
            "public_slug IS NULL OR demo_slug IS NULL", name="public_slug_not_on_a_demo"
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    # The Clerk user id (`sub` of the session token).
    owner_user_id: Mapped[str] = mapped_column(String(OWNER_USER_ID_MAX_LENGTH), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    # Set only for a demo business, which answers anyone signed in (plan,
    # Phase 7). Only the owner role sets it (scripts/set_demo_business.py).
    demo_slug: Mapped[str | None] = mapped_column(String(DEMO_SLUG_MAX_LENGTH), unique=True)
    # The link's address, askit.site/c/<public_slug> (plan, 8.2). The owner sets
    # it once, from the dashboard (8.3); support changes it as the owner role
    # (scripts/set_public_link.py).
    public_slug: Mapped[str | None] = mapped_column(String(PUBLIC_SLUG_MAX_LENGTH), unique=True)
    # The widget's snippet names the business by it (plan, 8.3); it never changes.
    public_key: Mapped[str] = mapped_column(
        String(PUBLIC_KEY_LENGTH),
        unique=True,
        server_default=text("'pk_' || substr(replace(gen_random_uuid()::text, '-', ''), 1, 20)"),
    )


class RetiredPublicSlug(Base):
    """A deleted business's link address, which no business takes for
    RETIRED_SLUG_MONTHS (plan, 8.4d; migration 0012). Only the deletion core
    writes it: as the owner role, or as the app role from Account (migration
    0015), which never deletes it."""

    __tablename__ = "retired_public_slugs"
    __table_args__ = (
        CheckConstraint(
            f"slug ~ '{PUBLIC_SLUG_PATTERN}' AND char_length(slug) >= {PUBLIC_SLUG_MIN_LENGTH}",
            name="slug_format",
        ),
    )

    slug: Mapped[str] = mapped_column(String(PUBLIC_SLUG_MAX_LENGTH), primary_key=True)
    retired_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
