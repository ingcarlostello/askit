from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from askit_api.conversations.constants import (
    MODEL_MAX_LENGTH,
    PROMPT_VERSION_MAX_LENGTH,
    REFUSAL_REASON_MAX_LENGTH,
)
from askit_api.core.db import Base


class Conversation(Base):
    """A run of questions in one channel; Test my bot's "New chat" starts one.

    Row-Level Security: the app role only sees and writes the rows of the
    business bound to the transaction (core.db.bind_business).
    """

    __tablename__ = "conversations"
    __table_args__ = (
        CheckConstraint("channel IN ('test', 'demo', 'link', 'widget')", name="channel"),
        # Target of the messages' foreign key, so a message can only belong to
        # a conversation of its own business.
        UniqueConstraint("business_id", "id"),
        Index("ix_conversations_business_id_updated_at", "business_id", "updated_at"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    business_id: Mapped[UUID] = mapped_column(ForeignKey("businesses.id", ondelete="CASCADE"))
    channel: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    # When its last message came: the list is sorted by it.
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Message(Base):
    """A question and its answer. It is also the usage record (rules, 17): the
    model, prompt version, tokens, cost and latency of the answer.

    Row-Level Security as for conversations. No visitor data (plan, 6.1).
    """

    __tablename__ = "messages"
    __table_args__ = (
        # Foreign key checks bypass Row-Level Security: the composite key keeps
        # each message in a conversation of its own business.
        ForeignKeyConstraint(
            ["business_id", "conversation_id"],
            ["conversations.business_id", "conversations.id"],
            ondelete="CASCADE",
        ),
        UniqueConstraint("business_id", "conversation_id", "position"),
        # Target of the uncovered questions' foreign key (migration 0013), so an
        # uncovered question can only point at a message of its own business.
        UniqueConstraint("business_id", "id"),
        # Usage's and Overview's counts over a period (migration 0014).
        Index("ix_messages_business_id_created_at", "business_id", "created_at"),
        CheckConstraint("position >= 0", name="position_not_negative"),
        CheckConstraint("language IN ('en', 'es')", name="language"),
        CheckConstraint("answerable = (refusal_reason IS NULL)", name="reason_when_refused"),
        CheckConstraint(
            "(llm_calls = 0) = (model IS NULL) AND (llm_calls = 0) = (prompt_version IS NULL)",
            name="model_when_called",
        ),
        CheckConstraint(
            "llm_calls >= 0 AND input_tokens >= 0 AND cached_input_tokens >= 0"
            " AND output_tokens >= 0 AND cost_micro_usd >= 0 AND latency_ms >= 0",
            name="usage_not_negative",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    business_id: Mapped[UUID]
    conversation_id: Mapped[UUID]
    # Order of the message inside its conversation.
    position: Mapped[int]
    question: Mapped[str] = mapped_column(Text)
    answerable: Mapped[bool]
    # The answer, or the fixed refusal when it isn't answerable.
    answer: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(2))
    # Why it became the refusal (chat.helpers.RefusalReason); never shown.
    refusal_reason: Mapped[str | None] = mapped_column(String(REFUSAL_REASON_MAX_LENGTH))
    # A copy of each cited passage as it was shown, so the conversation keeps
    # its sources when a document is replaced or deleted.
    citations: Mapped[list[dict[str, object]]] = mapped_column(JSONB)
    # Null when the model wasn't called (no passage found).
    model: Mapped[str | None] = mapped_column(String(MODEL_MAX_LENGTH))
    prompt_version: Mapped[str | None] = mapped_column(String(PROMPT_VERSION_MAX_LENGTH))
    llm_calls: Mapped[int]
    input_tokens: Mapped[int]
    cached_input_tokens: Mapped[int]
    output_tokens: Mapped[int]
    cost_micro_usd: Mapped[int]
    latency_ms: Mapped[int]
    # Test my bot's side by side: the answer without documents, with its own
    # usage. SQL NULL for every other question (none_as_null: never JSON null).
    without_documents: Mapped[dict[str, object] | None] = mapped_column(JSONB(none_as_null=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
