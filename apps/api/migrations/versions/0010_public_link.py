"""The public link: the business's address, its channel settings, the customers'
monthly count and the link channel, with Row-Level Security.

Revision ID: 0010
Revises: 0009
Create Date: 2026-11-17

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0010"
down_revision: str | Sequence[str] | None = "0009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # The link's address, askit.site/c/<public_slug> (plan, 8.2): 3 to 40
    # lowercase letters and digits, in words joined by single hyphens. Only the
    # owner role sets it (scripts/set_public_link.py): askit_app can't update
    # businesses, and gets no new grant on it here.
    op.add_column("businesses", sa.Column("public_slug", sa.String(length=40), nullable=True))
    op.create_unique_constraint(op.f("uq_businesses_public_slug"), "businesses", ["public_slug"])
    op.create_check_constraint(
        op.f("ck_businesses_public_slug_format"),
        "businesses",
        "public_slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$' AND char_length(public_slug) >= 3",
    )
    # A demo business never gets a link (plan, Phase 8).
    op.create_check_constraint(
        op.f("ck_businesses_public_slug_not_on_a_demo"),
        "businesses",
        "public_slug IS NULL OR demo_slug IS NULL",
    )

    # The link's chats are a channel of their own.
    op.drop_constraint(op.f("ck_conversations_channel"), "conversations", type_="check")
    op.create_check_constraint(
        op.f("ck_conversations_channel"), "conversations", "channel IN ('test', 'demo', 'link')"
    )

    # A business's customer channels, one row per business: the link now, the
    # widget from 8.3. The link stays off until the owner role turns it on.
    op.create_table(
        "channel_settings",
        sa.Column("business_id", sa.Uuid(), nullable=False),
        sa.Column("link_enabled", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["business_id"],
            ["businesses.id"],
            name=op.f("fk_channel_settings_business_id_businesses"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("business_id", name=op.f("pk_channel_settings")),
    )

    # The customers' questions per period (plan, 10.3): the calendar month in
    # UTC until 8.4 brings Polar's billing cycle. Counted from 8.2c.
    op.create_table(
        "monthly_question_counts",
        sa.Column("business_id", sa.Uuid(), nullable=False),
        sa.Column("period_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("period_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("questions", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "questions >= 0", name=op.f("ck_monthly_question_counts_questions_not_negative")
        ),
        sa.CheckConstraint(
            "period_end > period_start", name=op.f("ck_monthly_question_counts_period_forward")
        ),
        sa.ForeignKeyConstraint(
            ["business_id"],
            ["businesses.id"],
            name=op.f("fk_monthly_question_counts_business_id_businesses"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "business_id", "period_start", name=op.f("pk_monthly_question_counts")
        ),
    )

    # Row-Level Security as for the other business tables (migrations 0003,
    # 0005, 0006 and 0009): askit_app only sees the rows of the business bound
    # to the transaction.
    op.execute("ALTER TABLE channel_settings ENABLE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY business_isolation ON channel_settings TO askit_app
        USING (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        WITH CHECK (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        """
    )
    op.execute("ALTER TABLE monthly_question_counts ENABLE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY business_isolation ON monthly_question_counts TO askit_app
        USING (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        WITH CHECK (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        """
    )

    # Least privilege. The API only reads the link's settings: the owner role
    # writes them, until 8.3 lets owners set their channels. A question
    # reserves its place in the month (INSERT or UPDATE) and gives it back if
    # it fails on Askit's side (UPDATE). Never DELETE or TRUNCATE, which
    # ignores Row-Level Security.
    op.execute("GRANT SELECT ON channel_settings TO askit_app")
    op.execute("GRANT SELECT, INSERT, UPDATE ON monthly_question_counts TO askit_app")


def downgrade() -> None:
    # The policies, Row-Level Security and the grants go with the tables.
    op.drop_table("monthly_question_counts")
    op.drop_table("channel_settings")

    # The old rule only allows test and demo chats: the link's go, with their
    # messages.
    op.execute("DELETE FROM conversations WHERE channel = 'link'")
    op.drop_constraint(op.f("ck_conversations_channel"), "conversations", type_="check")
    op.create_check_constraint(
        op.f("ck_conversations_channel"), "conversations", "channel IN ('test', 'demo')"
    )

    op.drop_constraint(op.f("ck_businesses_public_slug_not_on_a_demo"), "businesses", type_="check")
    op.drop_constraint(op.f("ck_businesses_public_slug_format"), "businesses", type_="check")
    op.drop_constraint(op.f("uq_businesses_public_slug"), "businesses", type_="unique")
    op.drop_column("businesses", "public_slug")
