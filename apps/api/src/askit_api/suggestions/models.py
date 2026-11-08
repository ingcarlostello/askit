from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, func, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from askit_api.core.db import Base
from askit_api.suggestions.constants import (
    FINGERPRINT_LENGTH,
    MODEL_MAX_LENGTH,
    PROMPT_VERSION_MAX_LENGTH,
)


class SuggestedQuestions(Base):
    """The questions Askit suggested for one state of the business's passages
    (plan, Phase 5), in English and Spanish. One row per time they were
    written, which is also that call's usage record (rules, 17). The newest
    set for the passages as they are now, with the current prompt, is the one
    shown.

    Row-Level Security: the app role only sees and writes the rows of the
    business bound to the transaction (core.db.bind_business).
    """

    __tablename__ = "suggested_questions"
    __table_args__ = (
        CheckConstraint("llm_calls > 0", name="model_called"),
        CheckConstraint(
            "input_tokens >= 0 AND cached_input_tokens >= 0 AND output_tokens >= 0"
            " AND cost_micro_usd >= 0 AND latency_ms >= 0",
            name="usage_not_negative",
        ),
        Index("ix_suggested_questions_business_id_created_at", "business_id", "created_at"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    business_id: Mapped[UUID] = mapped_column(ForeignKey("businesses.id", ondelete="CASCADE"))
    # The passages they were written from (repository.passages_fingerprint):
    # once it no longer matches, they are written again.
    passages_fingerprint: Mapped[str] = mapped_column(String(FINGERPRINT_LENGTH))
    # [{"en": "…", "es": "…"}], up to four; empty when the model gave none
    # that Askit accepts.
    questions: Mapped[list[dict[str, str]]] = mapped_column(JSONB)
    model: Mapped[str] = mapped_column(String(MODEL_MAX_LENGTH))
    prompt_version: Mapped[str] = mapped_column(String(PROMPT_VERSION_MAX_LENGTH))
    llm_calls: Mapped[int]
    input_tokens: Mapped[int]
    cached_input_tokens: Mapped[int]
    output_tokens: Mapped[int]
    cost_micro_usd: Mapped[int]
    latency_ms: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
