"""Create suggested_questions, with Row-Level Security.

Revision ID: 0006
Revises: 0005
Create Date: 2026-11-07

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0006"
down_revision: str | Sequence[str] | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "suggested_questions",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("business_id", sa.Uuid(), nullable=False),
        sa.Column("passages_fingerprint", sa.String(length=32), nullable=False),
        sa.Column("questions", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("model", sa.String(length=50), nullable=False),
        sa.Column("prompt_version", sa.String(length=50), nullable=False),
        sa.Column("llm_calls", sa.Integer(), nullable=False),
        sa.Column("input_tokens", sa.Integer(), nullable=False),
        sa.Column("cached_input_tokens", sa.Integer(), nullable=False),
        sa.Column("output_tokens", sa.Integer(), nullable=False),
        sa.Column("cost_micro_usd", sa.Integer(), nullable=False),
        sa.Column("latency_ms", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("llm_calls > 0", name=op.f("ck_suggested_questions_model_called")),
        sa.CheckConstraint(
            "input_tokens >= 0 AND cached_input_tokens >= 0 AND output_tokens >= 0"
            " AND cost_micro_usd >= 0 AND latency_ms >= 0",
            name=op.f("ck_suggested_questions_usage_not_negative"),
        ),
        sa.ForeignKeyConstraint(
            ["business_id"],
            ["businesses.id"],
            name=op.f("fk_suggested_questions_business_id_businesses"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_suggested_questions")),
    )
    op.create_index(
        "ix_suggested_questions_business_id_created_at",
        "suggested_questions",
        ["business_id", "created_at"],
    )

    # Row-Level Security as for the other business tables (migrations 0003 and
    # 0005): askit_app only sees and writes the rows of the business bound to
    # the transaction.
    op.execute("ALTER TABLE suggested_questions ENABLE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY business_isolation ON suggested_questions TO askit_app
        USING (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        WITH CHECK (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        """
    )

    # Least privilege: each set is written once, as the record of its call.
    # Never TRUNCATE, which ignores Row-Level Security.
    op.execute("GRANT SELECT, INSERT ON suggested_questions TO askit_app")


def downgrade() -> None:
    # The policy, Row-Level Security, the grant and the index go with the table.
    op.drop_table("suggested_questions")
