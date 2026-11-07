from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel

from askit_api.conversations.constants import ConversationChannel
from askit_api.core.i18n import Locale
from askit_api.ingestion.extractors.base import BlockLocation

# Answered or refused. Phase 6 tells the two kinds of refusal apart.
type AnswerFilter = Literal["answered", "refused"]


class CitationOut(BaseModel):
    """A cited passage, as it was when the answer was written."""

    chunk_id: UUID
    document_id: UUID
    source_name: str
    location: BlockLocation
    content: str
    # The sentence to highlight, exactly as it appears in `content`.
    quote: str | None


class ConversationSummaryOut(BaseModel):
    id: UUID
    channel: ConversationChannel
    created_at: datetime
    # When its last message came.
    updated_at: datetime
    first_question: str
    message_count: int
    answered_count: int
    refused_count: int
    # The languages its questions were answered in.
    languages: list[Locale]


class ConversationListOut(BaseModel):
    """The most recent conversations first."""

    conversations: list[ConversationSummaryOut]


class MessageOut(BaseModel):
    id: UUID
    question: str
    answerable: bool
    # The answer, or the fixed refusal.
    answer: str
    language: Locale
    citations: list[CitationOut]
    # Only for a question asked side by side in Test my bot.
    without_documents_answer: str | None
    created_at: datetime


class ConversationOut(BaseModel):
    id: UUID
    channel: ConversationChannel
    created_at: datetime
    updated_at: datetime
    # In the order they were asked.
    messages: list[MessageOut]
