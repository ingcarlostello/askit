from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from askit_api.chat.constants import QUESTION_MAX_CHARS
from askit_api.chat.helpers import RefusalReason
from askit_api.chat.schemas import CallUsageOut, PassageOut
from askit_api.conversations.schemas import RefusalKind
from askit_api.core.i18n import Locale
from askit_api.eval.constants import MAX_SIMILARITY_QUESTIONS, MAX_TOP_K
from askit_api.llm.pricing import DeepSeekModel

type QuestionText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=QUESTION_MAX_CHARS)
]


class EvalQuestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    business_id: UUID
    question: QuestionText
    # The refusal's language when the question's is unknown.
    locale: Locale
    # What the configuration changes. None keeps the API's own setting.
    top_k: Annotated[int, Field(ge=1, le=MAX_TOP_K)] | None = None
    similarity_threshold: Annotated[float, Field(gt=0, lt=1)] | None = None
    model: DeepSeekModel | None = None


class EvalTimingsOut(BaseModel):
    """Where the answer's time went, in milliseconds."""

    embedding_ms: int
    search_ms: int
    # Every call to the model, retries and their pauses included.
    model_ms: int
    # The answer's latency: from the embedding to the citation check.
    total_ms: int


class EvalConfigOut(BaseModel):
    """The configuration the answer was given with, overrides applied."""

    top_k: int
    similarity_threshold: float
    model: DeepSeekModel
    prompt_version: str


class EvalSimilaritiesRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    questions: Annotated[
        list[QuestionText], Field(min_length=2, max_length=MAX_SIMILARITY_QUESTIONS)
    ]


class EvalSimilaritiesOut(BaseModel):
    """How alike each pair of questions is, with the chat's own question
    vectors: the cosine similarity, 1 minus pgvector's cosine distance."""

    embedding_model: str
    # Row i, column j: questions i and j, in the order they were sent.
    similarities: list[list[float]]


class EvalAnswerOut(BaseModel):
    answerable: bool
    refusal_kind: RefusalKind | None
    # Why the answer became the refusal. Only the evaluation sees it.
    refusal_reason: RefusalReason | None
    answer: str
    language: Locale
    # Every passage found, with its relevance and whether it was cited.
    passages: list[PassageOut]
    usage: CallUsageOut
    timings: EvalTimingsOut
    config: EvalConfigOut
