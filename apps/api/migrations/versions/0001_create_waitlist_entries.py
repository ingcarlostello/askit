"""Create the app role and the waitlist_entries table.

Revision ID: 0001
Revises:
Create Date: 2026-11-03

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # The API connects as askit_app, which owns nothing and so can never bypass
    # Row-Level Security (rules, 16). It is created here, in SQL, on purpose:
    # roles made from the Neon console or API get BYPASSRLS and membership in
    # neon_superuser. Login and password are set afterwards, per branch
    # (docs/DEPLOYMENT.md).
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'askit_app') THEN
                CREATE ROLE askit_app NOLOGIN;
            END IF;
        END
        $$
        """
    )
    op.execute("GRANT USAGE ON SCHEMA public TO askit_app")

    op.create_table(
        "waitlist_entries",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("business_type", sa.String(length=20), nullable=True),
        sa.Column("locale", sa.String(length=2), nullable=False),
        sa.Column("consented_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("policy_version", sa.String(length=20), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "business_type IN ('restaurant', 'store', 'services', 'other')",
            name=op.f("ck_waitlist_entries_business_type"),
        ),
        sa.CheckConstraint(
            "email = lower(email)", name=op.f("ck_waitlist_entries_email_lowercase")
        ),
        sa.CheckConstraint("locale IN ('en', 'es')", name=op.f("ck_waitlist_entries_locale")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_waitlist_entries")),
        sa.UniqueConstraint("email", name=op.f("uq_waitlist_entries_email")),
    )
    # Only what the API does today: add entries and read the new id back.
    op.execute("GRANT SELECT, INSERT ON waitlist_entries TO askit_app")


def downgrade() -> None:
    op.drop_table("waitlist_entries")
    op.execute("REVOKE USAGE ON SCHEMA public FROM askit_app")
    # The role stays: in Neon it holds the app's login and is managed there.
