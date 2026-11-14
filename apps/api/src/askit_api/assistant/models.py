from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from askit_api.assistant.constants import (
    CONTACT_KIND_MAX_LENGTH,
    CONTACT_VALUE_MAX_CHARS,
    GREETING_MAX_CHARS,
    NAME_MAX_CHARS,
)
from askit_api.core.db import Base


class AssistantSettings(Base):
    """What the owner wrote in the Assistant (plan, 5.6; design 2d): one row per
    business, created on the first save. NULL is "not written": the replies
    then say "this business", and the chat greets with Askit's greeting.

    Row-Level Security: the app role only sees and writes the row of the
    business bound to the transaction (core.db.bind_business).
    """

    __tablename__ = "assistant_settings"
    __table_args__ = (
        CheckConstraint(
            "contact_kind IN ('whatsapp', 'phone', 'email', 'url')", name="contact_kind_known"
        ),
        CheckConstraint(
            "(contact_kind IS NULL) = (contact_value IS NULL)", name="contact_complete"
        ),
        CheckConstraint(
            "name <> '' AND greeting_en <> '' AND greeting_es <> '' AND contact_value <> ''",
            name="texts_not_blank",
        ),
        CheckConstraint(
            "CASE WHEN suggested_questions IS NULL THEN true"
            " WHEN jsonb_typeof(suggested_questions) = 'array'"
            " THEN jsonb_array_length(suggested_questions) <= 4 ELSE false END",
            name="suggested_questions_at_most_four",
        ),
    )

    business_id: Mapped[UUID] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"), primary_key=True
    )
    name: Mapped[str | None] = mapped_column(String(NAME_MAX_CHARS))
    greeting_en: Mapped[str | None] = mapped_column(String(GREETING_MAX_CHARS))
    greeting_es: Mapped[str | None] = mapped_column(String(GREETING_MAX_CHARS))
    # chat.constants.ContactKind, and its value; both or neither.
    contact_kind: Mapped[str | None] = mapped_column(String(CONTACT_KIND_MAX_LENGTH))
    contact_value: Mapped[str | None] = mapped_column(String(CONTACT_VALUE_MAX_CHARS))
    # The owner's suggested questions, [{"en": "…", "es": "…"}] with either one
    # missing, up to four (8.1c). NULL: Askit's own; []: none.
    suggested_questions: Mapped[list[dict[str, str | None]] | None] = mapped_column(
        JSONB(none_as_null=True)
    )
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
