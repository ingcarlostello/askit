from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel

from askit_api.conversations.constants import ConversationChannel
from askit_api.core.i18n import Locale
from askit_api.ingestion.extractors.base import BlockLocation

# The two refusals of the plan's section 6: on topic but not in the documents,
# or nothing to do with the business.
type RefusalKind = Literal["not_documented", "off_topic"]
type AnswerFilter = Literal["answered", "not_documented", "off_topic"]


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
    not_documented_count: int
    off_topic_count: int
    # The languages its questions were answered in.
    languages: list[Locale]


class ConversationListOut(BaseModel):
    """A page of the list, the most recent conversations first."""

    conversations: list[ConversationSummaryOut]
    # Asks for the next page as `before`; None on the last one.
    next_cursor: str | None


class MessageOut(BaseModel):
    id: UUID
    question: str
    answerable: bool
    # Which refusal it is; None for an answer.
    refusal_kind: RefusalKind | None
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
