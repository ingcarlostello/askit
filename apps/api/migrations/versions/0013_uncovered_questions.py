"""Uncovered questions (plan, 8.5): the groups of refused questions and the
questions in them, with Row-Level Security.

A group keeps the vector of its first question, the anchor every later refusal
is compared with. A question's text stays in messages, which gains UNIQUE
(business_id, id) for the composite key; building it briefly blocks writes to
messages. askit_app deletes nothing here: a question goes only with its
message or its group, by cascade, and a trigger drops a group with its last
question, so no vector outlives them.

Revision ID: 0013
Revises: 0012
Create Date: 2026-11-27

"""

from collections.abc import Sequence
from datetime import datetime

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import VECTOR

# revision identifiers, used by Alembic.
revision: str = "0013"
down_revision: str | Sequence[str] | None = "0012"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

KINDS = "'not_documented', 'off_topic'"


def created_now(name: str) -> sa.Column[datetime]:
    return sa.Column(
        name, sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
    )


def isolate(table: str) -> None:
    """Row-Level Security as for every business table (migration 0003)."""
    op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
    op.execute(
        f"""
        CREATE POLICY business_isolation ON {table} TO askit_app
        USING (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        WITH CHECK (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        """
    )


def upgrade() -> None:
    op.create_unique_constraint(
        op.f("uq_messages_business_id_id"), "messages", ["business_id", "id"]
    )

    op.create_table(
        "uncovered_groups",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("business_id", sa.Uuid(), nullable=False),
        sa.Column("embedding", VECTOR(1024), nullable=False),
        sa.Column("embedding_model", sa.String(length=50), nullable=False),
        sa.Column("detected_kind", sa.String(length=20), nullable=False),
        sa.Column("owner_kind", sa.String(length=20), nullable=True),
        sa.Column("status", sa.String(length=20), server_default="open", nullable=False),
        sa.Column("resolved_by", sa.String(length=20), nullable=True),
        sa.Column("faq_document_id", sa.Uuid(), nullable=True),
        sa.Column("hits_since_resolved", sa.Integer(), server_default="0", nullable=False),
        created_now("created_at"),
        created_now("status_changed_at"),
        sa.CheckConstraint(
            f"detected_kind IN ({KINDS})", name=op.f("ck_uncovered_groups_detected_kind")
        ),
        sa.CheckConstraint(f"owner_kind IN ({KINDS})", name=op.f("ck_uncovered_groups_owner_kind")),
        sa.CheckConstraint(
            "status IN ('open', 'resolved', 'dismissed')", name=op.f("ck_uncovered_groups_status")
        ),
        sa.CheckConstraint(
            "resolved_by IN ('faq', 'covered', 'answer')",
            name=op.f("ck_uncovered_groups_resolved_by"),
        ),
        sa.CheckConstraint(
            "status <> 'resolved' OR resolved_by IS NOT NULL",
            name=op.f("ck_uncovered_groups_resolved_how"),
        ),
        sa.CheckConstraint(
            "faq_document_id IS NULL OR resolved_by = 'faq'",
            name=op.f("ck_uncovered_groups_faq_resolves"),
        ),
        sa.CheckConstraint(
            "hits_since_resolved >= 0", name=op.f("ck_uncovered_groups_hits_not_negative")
        ),
        sa.ForeignKeyConstraint(
            ["business_id"],
            ["businesses.id"],
            name=op.f("fk_uncovered_groups_business_id_businesses"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_uncovered_groups")),
        sa.UniqueConstraint("business_id", "id", name=op.f("uq_uncovered_groups_business_id_id")),
    )
    op.create_index(
        "ix_uncovered_groups_business_id_embedding_model",
        "uncovered_groups",
        ["business_id", "embedding_model"],
    )
    # The FAQ that resolved a group, in its own business. Deleting it in
    # Documents keeps the group resolved and only forgets the document.
    op.execute(
        """
        ALTER TABLE uncovered_groups
        ADD CONSTRAINT fk_uncovered_groups_faq_document_documents
        FOREIGN KEY (business_id, faq_document_id) REFERENCES documents (business_id, id)
        ON DELETE SET NULL (faq_document_id)
        """
    )

    op.create_table(
        "uncovered_questions",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("business_id", sa.Uuid(), nullable=False),
        sa.Column("group_id", sa.Uuid(), nullable=False),
        sa.Column("message_id", sa.Uuid(), nullable=False),
        sa.Column("channel", sa.String(length=20), nullable=False),
        sa.Column("language", sa.String(length=2), nullable=False),
        sa.Column("refusal_reason", sa.String(length=30), nullable=False),
        sa.Column("asked_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "channel IN ('link', 'widget', 'demo')", name=op.f("ck_uncovered_questions_channel")
        ),
        sa.CheckConstraint(
            "language IN ('en', 'es')", name=op.f("ck_uncovered_questions_language")
        ),
        # Foreign key checks bypass Row-Level Security: the composite keys keep
        # each question in a group and on a message of its own business.
        sa.ForeignKeyConstraint(
            ["business_id", "group_id"],
            ["uncovered_groups.business_id", "uncovered_groups.id"],
            name=op.f("fk_uncovered_questions_business_id_group_id_uncovered_groups"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["business_id", "message_id"],
            ["messages.business_id", "messages.id"],
            name=op.f("fk_uncovered_questions_business_id_message_id_messages"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_uncovered_questions")),
        sa.UniqueConstraint("message_id", name=op.f("uq_uncovered_questions_message_id")),
    )
    op.create_index(
        "ix_uncovered_questions_business_id_group_id",
        "uncovered_questions",
        ["business_id", "group_id"],
    )
    op.create_index(
        "ix_uncovered_questions_business_id_asked_at",
        "uncovered_questions",
        ["business_id", "asked_at"],
    )

    isolate("uncovered_groups")
    isolate("uncovered_questions")

    # A group goes with its last question: when a message is deleted (a
    # business, an account, the retention), no question and no vector stay.
    op.execute(
        """
        CREATE FUNCTION drop_empty_uncovered_group() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            DELETE FROM uncovered_groups AS g
            WHERE g.business_id = OLD.business_id AND g.id = OLD.group_id
              AND NOT EXISTS (
                SELECT 1 FROM uncovered_questions AS q
                WHERE q.business_id = OLD.business_id AND q.group_id = OLD.group_id
              );
            RETURN NULL;
        END
        $$
        """
    )
    op.execute(
        """
        CREATE TRIGGER drop_empty_uncovered_group
        AFTER DELETE ON uncovered_questions
        FOR EACH ROW EXECUTE FUNCTION drop_empty_uncovered_group()
        """
    )

    # Least privilege: a group changes (joined, moved, resolved); a question is
    # written once. No DELETE and never TRUNCATE, which ignores Row-Level Security.
    op.execute("GRANT SELECT, INSERT, UPDATE ON uncovered_groups TO askit_app")
    op.execute("GRANT SELECT, INSERT ON uncovered_questions TO askit_app")


def downgrade() -> None:
    # Policies, Row-Level Security, grants, indexes and the trigger go with the
    # tables; the function and the messages' constraint don't.
    op.drop_table("uncovered_questions")
    op.drop_table("uncovered_groups")
    op.execute("DROP FUNCTION drop_empty_uncovered_group()")
    op.drop_constraint(op.f("uq_messages_business_id_id"), "messages", type_="unique")
