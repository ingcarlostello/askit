"""Create conversations and messages, with Row-Level Security.

Revision ID: 0005
Revises: 0004
Create Date: 2026-11-07

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0005"
down_revision: str | Sequence[str] | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "conversations",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("business_id", sa.Uuid(), nullable=False),
        sa.Column("channel", sa.String(length=20), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("channel IN ('test')", name=op.f("ck_conversations_channel")),
        sa.ForeignKeyConstraint(
            ["business_id"],
            ["businesses.id"],
            name=op.f("fk_conversations_business_id_businesses"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_conversations")),
        sa.UniqueConstraint("business_id", "id", name=op.f("uq_conversations_business_id_id")),
    )
    op.create_index(
        "ix_conversations_business_id_updated_at", "conversations", ["business_id", "updated_at"]
    )

    op.create_table(
        "messages",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("business_id", sa.Uuid(), nullable=False),
        sa.Column("conversation_id", sa.Uuid(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("answerable", sa.Boolean(), nullable=False),
        sa.Column("answer", sa.Text(), nullable=False),
        sa.Column("language", sa.String(length=2), nullable=False),
        sa.Column("refusal_reason", sa.String(length=30), nullable=True),
        sa.Column("citations", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("model", sa.String(length=50), nullable=True),
        sa.Column("prompt_version", sa.String(length=50), nullable=True),
        sa.Column("llm_calls", sa.Integer(), nullable=False),
        sa.Column("input_tokens", sa.Integer(), nullable=False),
        sa.Column("cached_input_tokens", sa.Integer(), nullable=False),
        sa.Column("output_tokens", sa.Integer(), nullable=False),
        sa.Column("cost_micro_usd", sa.Integer(), nullable=False),
        sa.Column("latency_ms", sa.Integer(), nullable=False),
        sa.Column("without_documents", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("position >= 0", name=op.f("ck_messages_position_not_negative")),
        sa.CheckConstraint("language IN ('en', 'es')", name=op.f("ck_messages_language")),
        sa.CheckConstraint(
            "answerable = (refusal_reason IS NULL)", name=op.f("ck_messages_reason_when_refused")
        ),
        sa.CheckConstraint(
            "(llm_calls = 0) = (model IS NULL) AND (llm_calls = 0) = (prompt_version IS NULL)",
            name=op.f("ck_messages_model_when_called"),
        ),
        sa.CheckConstraint(
            "llm_calls >= 0 AND input_tokens >= 0 AND cached_input_tokens >= 0"
            " AND output_tokens >= 0 AND cost_micro_usd >= 0 AND latency_ms >= 0",
            name=op.f("ck_messages_usage_not_negative"),
        ),
        # Foreign key checks bypass Row-Level Security: the composite key keeps
        # each message in a conversation of its own business.
        sa.ForeignKeyConstraint(
            ["business_id", "conversation_id"],
            ["conversations.business_id", "conversations.id"],
            name=op.f("fk_messages_business_id_conversation_id_conversations"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_messages")),
        sa.UniqueConstraint(
            "business_id",
            "conversation_id",
            "position",
            name=op.f("uq_messages_business_id_conversation_id_position"),
        ),
    )

    # Row-Level Security as for documents and chunks (migration 0003): askit_app
    # only sees and writes the rows of the business bound to the transaction.
    op.execute("ALTER TABLE conversations ENABLE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY business_isolation ON conversations TO askit_app
        USING (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        WITH CHECK (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        """
    )
    op.execute("ALTER TABLE messages ENABLE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY business_isolation ON messages TO askit_app
        USING (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        WITH CHECK (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        """
    )

    # Least privilege: a conversation only moves its last-message time; a
    # message is written once. Never TRUNCATE, which ignores Row-Level Security.
    op.execute("GRANT SELECT, INSERT, UPDATE ON conversations TO askit_app")
    op.execute("GRANT SELECT, INSERT ON messages TO askit_app")


def downgrade() -> None:
    # Policies, Row-Level Security, grants and the index go with the tables.
    op.drop_table("messages")
    op.drop_table("conversations")
