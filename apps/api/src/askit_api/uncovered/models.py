from datetime import datetime
from uuid import UUID

from pgvector.sqlalchemy import VECTOR
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from askit_api.conversations.constants import REFUSAL_REASON_MAX_LENGTH
from askit_api.core.db import Base
from askit_api.documents.constants import EMBEDDING_DIMENSIONS, EMBEDDING_MODEL_MAX_LENGTH
from askit_api.uncovered.constants import CHANNEL_MAX_LENGTH, KIND_MAX_LENGTH, STATUS_MAX_LENGTH

KINDS = "'not_documented', 'off_topic'"


class UncoveredGroup(Base):
    """Refused questions that ask for the same thing (plan, 8.5). Its anchor is
    its first question's vector: every later refusal is compared with it.

    Row-Level Security: the app role only sees and writes the rows of the
    business bound to the transaction, and never deletes one: a trigger drops a
    group with its last question (migration 0013).
    """

    __tablename__ = "uncovered_groups"
    __table_args__ = (
        CheckConstraint(f"detected_kind IN ({KINDS})", name="detected_kind"),
        CheckConstraint(f"owner_kind IN ({KINDS})", name="owner_kind"),
        CheckConstraint("status IN ('open', 'resolved', 'dismissed')", name="status"),
        CheckConstraint("resolved_by IN ('faq', 'covered', 'answer')", name="resolved_by"),
        CheckConstraint("status <> 'resolved' OR resolved_by IS NOT NULL", name="resolved_how"),
        CheckConstraint("faq_document_id IS NULL OR resolved_by = 'faq'", name="faq_resolves"),
        CheckConstraint("hits_since_resolved >= 0", name="hits_not_negative"),
        # Target of the questions' foreign key.
        UniqueConstraint("business_id", "id"),
        Index("ix_uncovered_groups_business_id_embedding_model", "business_id", "embedding_model"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    business_id: Mapped[UUID] = mapped_column(ForeignKey("businesses.id", ondelete="CASCADE"))
    # The first question's vector and the model that made it: only questions
    # embedded with the same model are compared with it.
    embedding: Mapped[list[float]] = mapped_column(VECTOR(EMBEDDING_DIMENSIONS))
    embedding_model: Mapped[str] = mapped_column(String(EMBEDDING_MODEL_MAX_LENGTH))
    # Its list, from its questions' refusals: one not documented question puts
    # it under "Not in your documents".
    detected_kind: Mapped[str] = mapped_column(String(KIND_MAX_LENGTH))
    # The list the owner moved it to, which wins over the detected one (8.5b).
    owner_kind: Mapped[str | None] = mapped_column(String(KIND_MAX_LENGTH))
    status: Mapped[str] = mapped_column(String(STATUS_MAX_LENGTH), server_default="open")
    # How it was last resolved; a refusal that reopens it keeps it.
    resolved_by: Mapped[str | None] = mapped_column(String(STATUS_MAX_LENGTH))
    # The FAQ "Answer it" saved (8.5b). Its composite foreign key, with ON
    # DELETE SET NULL (faq_document_id), is written in migration 0013.
    faq_document_id: Mapped[UUID | None]
    hits_since_resolved: Mapped[int] = mapped_column(server_default="0")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    # When its status last changed: dismissed, resolved or reopened.
    status_changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class UncoveredQuestion(Base):
    """A refused question in its group. Its text stays in its message; this row
    keeps where and how it was refused (plan, 8.5). Written once.

    Row-Level Security as for groups. It goes only with its message or its
    group, by cascade.
    """

    __tablename__ = "uncovered_questions"
    __table_args__ = (
        # Foreign key checks bypass Row-Level Security: the composite keys keep
        # each question in a group and on a message of its own business.
        ForeignKeyConstraint(
            ["business_id", "group_id"],
            ["uncovered_groups.business_id", "uncovered_groups.id"],
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(
            ["business_id", "message_id"],
            ["messages.business_id", "messages.id"],
            ondelete="CASCADE",
        ),
        # A message is recorded once, so the backfill can run again (8.5a3).
        UniqueConstraint("message_id"),
        CheckConstraint("channel IN ('link', 'widget', 'demo')", name="channel"),
        CheckConstraint("language IN ('en', 'es')", name="language"),
        Index("ix_uncovered_questions_business_id_group_id", "business_id", "group_id"),
        Index("ix_uncovered_questions_business_id_asked_at", "business_id", "asked_at"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    business_id: Mapped[UUID]
    group_id: Mapped[UUID]
    message_id: Mapped[UUID]
    channel: Mapped[str] = mapped_column(String(CHANNEL_MAX_LENGTH))
    language: Mapped[str] = mapped_column(String(2))
    refusal_reason: Mapped[str] = mapped_column(String(REFUSAL_REASON_MAX_LENGTH))
    # When its message was asked: the map counts by it, and the backfill keeps
    # the original time.
    asked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
