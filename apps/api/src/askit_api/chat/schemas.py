from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from askit_api.chat.constants import QUESTION_MAX_CHARS
from askit_api.conversations.schemas import RefusalKind
from askit_api.core.i18n import Locale
from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.extractors.base import BlockLocation
from askit_api.limits.schemas import DailyQuotaOut

# "side_by_side" also answers without documents, to compare (design 2b).
type AnswerMode = Literal["documents", "side_by_side"]


class TestQuestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=QUESTION_MAX_CHARS)
    ]
    mode: AnswerMode = "documents"
    # The dashboard's language: the refusal's when the question's is unknown.
    locale: Locale
    # The test chat to continue; none starts a new one ("New chat").
    conversation_id: UUID | None = None


class CallUsageOut(BaseModel):
    """What an answer took, retries included (rules, 17)."""

    # None when the model wasn't called (no passage reached the threshold).
    model: str | None
    input_tokens: int
    cached_input_tokens: int
    output_tokens: int
    cost_micro_usd: int
    latency_ms: int


class PassageOut(BaseModel):
    """A passage the search found, in order of relevance."""

    chunk_id: UUID
    document_id: UUID
    source_name: str
    # Its document's format, labeled next to the passage (design 2b).
    format: DocumentFormat
    location: BlockLocation
    content: str
    # Cosine similarity with the question, from 0 to 1.
    relevance: float
    cited: bool
    # The sentence the answer relies on, exactly as it appears in `content`,
    # for the highlight. None when not cited or when the model's quote isn't there.
    quote: str | None


class WithoutDocumentsOut(BaseModel):
    """What the model makes up with no documents. Only shown in Test my bot."""

    answer: str
    usage: CallUsageOut


class TestAnswerOut(BaseModel):
    # Where the question was stored: send `conversation_id` with the next one.
    conversation_id: UUID
    message_id: UUID
    # False: `answer` is the fixed refusal.
    answerable: bool
    # Which refusal it is; None for an answer.
    refusal_kind: RefusalKind | None
    answer: str
    language: Locale
    passages: list[PassageOut]
    usage: CallUsageOut
    without_documents: WithoutDocumentsOut | None
    # The business's test questions left after this one.
    quota: DailyQuotaOut


class ModelCitation(BaseModel):
    # The passage's number in the prompt, from 1.
    passage: int
    quote: str = ""


class ModelAnswer(BaseModel):
    """What the answer prompt (answer.v2 and later) asks the model to write,
    validated (rules, 7 and 17)."""

    language: Locale
    answerable: bool
    # Only counts when it isn't answerable.
    off_topic: bool = False
    answer: str = ""
    citations: list[ModelCitation] = Field(default_factory=list)


class ModelAnswerWithoutDocuments(BaseModel):
    """What prompt answer_without_documents.v1 asks the model to write."""

    answer: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
