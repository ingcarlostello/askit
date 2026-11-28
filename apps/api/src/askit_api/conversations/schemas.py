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


class UncoveredNoteOut(BaseModel):
    """Where a refused question went in Uncovered questions (plan, 8.5d3): its
    group, the group's list and status, and how many times the group's
    questions were asked, for the note that opens it."""

    group_id: UUID
    kind: RefusalKind
    # The uncovered package's GroupStatus, written out here: that package
    # depends on this one (tests/uncovered/test_helpers.py keeps them equal).
    status: Literal["open", "resolved", "dismissed"]
    times: int


class MessageOut(BaseModel):
    id: UUID
    question: str
    answerable: bool
    # Which refusal it is; None for an answer.
    refusal_kind: RefusalKind | None
    # The uncovered group it joined; None for an answer, a Test my bot
    # question, or a refusal no group holds.
    uncovered: UncoveredNoteOut | None
    # The answer, or the fixed refusal.
    answer: str
    language: Locale
    citations: list[CitationOut]
    # Only for a question asked side by side in Test my bot.
    without_documents_answer: str | None
    created_at: datetime


class LatestQuestionOut(BaseModel):
    """A recent question, as Overview lists it; it opens its conversation."""

    message_id: UUID
    conversation_id: UUID
    channel: ConversationChannel
    question: str
    language: Locale
    # Which refusal it is; None for an answer.
    refusal_kind: RefusalKind | None
    asked_at: datetime


class ConversationOut(BaseModel):
    id: UUID
    channel: ConversationChannel
    created_at: datetime
    updated_at: datetime
    # In the order they were asked.
    messages: list[MessageOut]
