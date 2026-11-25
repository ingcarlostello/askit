"""Billing (plan, 8.4): accounts, Askit's copy of Polar's subscriptions, the
webhook deliveries processed, the tombstones of deleted accounts and the
retired link addresses.

No business_id, so no Row-Level Security: each table is reached only through
its own package (rules, 16). askit_app reads all five and writes the first
three; the owner role writes the last two (8.4d's scripts) until 8.7.

Revision ID: 0012
Revises: 0011
Create Date: 2026-11-24

"""

from collections.abc import Sequence
from datetime import datetime

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0012"
down_revision: str | Sequence[str] | None = "0011"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def created_now(name: str) -> sa.Column[datetime]:
    return sa.Column(
        name, sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
    )


def upgrade() -> None:
    # An account that started a checkout or is comp: Clerk's email, stored
    # once it has access (8.4b); its language, set once; its consent (8.4c).
    op.create_table(
        "accounts",
        sa.Column("user_id", sa.String(length=255), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=True),
        sa.Column("locale", sa.String(length=2), nullable=True),
        sa.Column("consent_version", sa.String(length=20), nullable=True),
        sa.Column("consented_at", sa.DateTime(timezone=True), nullable=True),
        created_now("created_at"),
        sa.CheckConstraint("locale IN ('en', 'es')", name=op.f("ck_accounts_locale")),
        sa.CheckConstraint(
            "(consent_version IS NULL) = (consented_at IS NULL)",
            name=op.f("ck_accounts_consent_complete"),
        ),
        sa.PrimaryKeyConstraint("user_id", name=op.f("pk_accounts")),
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON accounts TO askit_app")

    # Askit's copy of each Polar subscription of the Pro product, from Polar's
    # signed webhooks. No email, name or address. Polar's API 2026-10 always
    # sends the period (checked on its payloads in 8.4a).
    op.create_table(
        "subscriptions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.String(length=255), nullable=False),
        sa.Column("customer_id", sa.Uuid(), nullable=False),
        sa.Column("product_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("current_period_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("current_period_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("cancel_at_period_end", sa.Boolean(), nullable=False),
        sa.Column("canceled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("past_due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("modified_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "status IN ('incomplete', 'incomplete_expired', 'trialing', 'active',"
            " 'past_due', 'canceled', 'unpaid', 'paused', 'trial_ended')",
            name=op.f("ck_subscriptions_status_known"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_subscriptions")),
    )
    op.create_index(op.f("ix_subscriptions_user_id"), "subscriptions", ["user_id"])
    op.execute("GRANT SELECT, INSERT, UPDATE ON subscriptions TO askit_app")

    # One row per webhook-id processed, so a repeated delivery changes nothing.
    op.create_table(
        "processed_webhook_events",
        sa.Column("webhook_id", sa.String(length=255), nullable=False),
        sa.Column("event_type", sa.String(length=100), nullable=False),
        created_now("received_at"),
        sa.PrimaryKeyConstraint("webhook_id", name=op.f("pk_processed_webhook_events")),
    )
    op.execute("GRANT SELECT, INSERT ON processed_webhook_events TO askit_app")

    # A deleted account's tombstone, purged after 30 days: the webhook ignores
    # its later events (8.4d).
    op.create_table(
        "deleted_accounts",
        sa.Column("user_id", sa.String(length=255), nullable=False),
        created_now("deleted_at"),
        sa.PrimaryKeyConstraint("user_id", name=op.f("pk_deleted_accounts")),
    )
    op.execute("GRANT SELECT ON deleted_accounts TO askit_app")

    # A deleted business's link address, which no business takes for 12
    # months (8.4d).
    op.create_table(
        "retired_public_slugs",
        sa.Column("slug", sa.String(length=40), nullable=False),
        created_now("retired_at"),
        sa.CheckConstraint(
            "slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$' AND char_length(slug) >= 3",
            name=op.f("ck_retired_public_slugs_slug_format"),
        ),
        sa.PrimaryKeyConstraint("slug", name=op.f("pk_retired_public_slugs")),
    )
    op.execute("GRANT SELECT ON retired_public_slugs TO askit_app")


def downgrade() -> None:
    # The grants and the index go with their tables.
    op.drop_table("retired_public_slugs")
    op.drop_table("deleted_accounts")
    op.drop_table("processed_webhook_events")
    op.drop_table("subscriptions")
    op.drop_table("accounts")
