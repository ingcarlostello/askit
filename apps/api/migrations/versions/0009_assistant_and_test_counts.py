"""The Assistant's settings and Test my bot's daily count, with Row-Level Security.

Revision ID: 0009
Revises: 0008
Create Date: 2026-11-13

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0009"
down_revision: str | Sequence[str] | None = "0008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # What the owner writes in the Assistant (plan 5.6, delivery 8.1): one row
    # per business, created on its first save. NULL is "not written".
    op.create_table(
        "assistant_settings",
        sa.Column("business_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=60), nullable=True),
        sa.Column("greeting_en", sa.String(length=300), nullable=True),
        sa.Column("greeting_es", sa.String(length=300), nullable=True),
        sa.Column("contact_kind", sa.String(length=20), nullable=True),
        sa.Column("contact_value", sa.String(length=200), nullable=True),
        # The owner's suggested questions (8.1c): NULL is Askit's own, [] none.
        sa.Column("suggested_questions", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "contact_kind IN ('whatsapp', 'phone', 'email', 'url')",
            name=op.f("ck_assistant_settings_contact_kind_known"),
        ),
        sa.CheckConstraint(
            "(contact_kind IS NULL) = (contact_value IS NULL)",
            name=op.f("ck_assistant_settings_contact_complete"),
        ),
        # The API stores a blank text as NULL.
        sa.CheckConstraint(
            "name <> '' AND greeting_en <> '' AND greeting_es <> '' AND contact_value <> ''",
            name=op.f("ck_assistant_settings_texts_not_blank"),
        ),
        # CASE, so jsonb_array_length never sees anything but an array.
        sa.CheckConstraint(
            "CASE WHEN suggested_questions IS NULL THEN true"
            " WHEN jsonb_typeof(suggested_questions) = 'array'"
            " THEN jsonb_array_length(suggested_questions) <= 4 ELSE false END",
            name=op.f("ck_assistant_settings_suggested_questions_at_most_four"),
        ),
        sa.ForeignKeyConstraint(
            ["business_id"],
            ["businesses.id"],
            name=op.f("fk_assistant_settings_business_id_businesses"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("business_id", name=op.f("pk_assistant_settings")),
    )

    # How many questions a business asked Test my bot per UTC day (plan 10.3).
    # Created now with the rest of 8.1's tables; counted from 8.1d.
    op.create_table(
        "test_question_counts",
        sa.Column("business_id", sa.Uuid(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("questions", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "questions >= 0", name=op.f("ck_test_question_counts_questions_not_negative")
        ),
        sa.ForeignKeyConstraint(
            ["business_id"],
            ["businesses.id"],
            name=op.f("fk_test_question_counts_business_id_businesses"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("business_id", "day", name=op.f("pk_test_question_counts")),
    )

    # Row-Level Security as for the other business tables (migrations 0003,
    # 0005 and 0006): askit_app only sees and writes the rows of the business
    # bound to the transaction.
    op.execute("ALTER TABLE assistant_settings ENABLE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY business_isolation ON assistant_settings TO askit_app
        USING (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        WITH CHECK (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        """
    )
    op.execute("ALTER TABLE test_question_counts ENABLE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY business_isolation ON test_question_counts TO askit_app
        USING (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        WITH CHECK (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        """
    )

    # Least privilege. The settings are saved again and again (INSERT, then
    # UPDATE) and go away only with their business. A question reserves its
    # place in the count (INSERT or UPDATE) and gives it back if it fails on
    # Askit's side (UPDATE). Never DELETE or TRUNCATE, which ignores
    # Row-Level Security.
    op.execute("GRANT SELECT, INSERT, UPDATE ON assistant_settings TO askit_app")
    op.execute("GRANT SELECT, INSERT, UPDATE ON test_question_counts TO askit_app")


def downgrade() -> None:
    # The policies, Row-Level Security and the grants go with the tables.
    op.drop_table("test_question_counts")
    op.drop_table("assistant_settings")
