from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints

from askit_api.businesses.constants import DEMO_SLUG_MAX_LENGTH, DEMO_SLUG_PATTERN
from askit_api.chat.constants import QUESTION_MAX_CHARS
from askit_api.conversations.schemas import RefusalKind
from askit_api.core.i18n import Locale
from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.extractors.base import BlockLocation


class DemoQuestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # The demo business's slug, as in /demo/la-terraza.
    business: Annotated[
        str, StringConstraints(pattern=DEMO_SLUG_PATTERN, max_length=DEMO_SLUG_MAX_LENGTH)
    ]
    question: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=QUESTION_MAX_CHARS)
    ]
    # The page's language: the refusal's when the question's is unknown.
    locale: Locale
    # The demo chat to continue; none starts a new one.
    conversation_id: UUID | None = None


class DemoQuotaOut(BaseModel):
    """The signed-in account's questions for today (plan, 10.3)."""

    questions_per_day: int
    questions_left: int
    # The next 00:00 UTC, when the count starts again (rules, 14).
    resets_at: datetime


class DemoBusinessOut(BaseModel):
    slug: str


class DemoOut(BaseModel):
    """The demo's businesses: their texts are the web's, by slug."""

    businesses: list[DemoBusinessOut]
    quota: DemoQuotaOut


class DemoPassageOut(BaseModel):
    """A passage the search found, as the visitor sees it: no relevance or
    cost (design 2c)."""

    chunk_id: UUID
    source_name: str
    format: DocumentFormat
    location: BlockLocation
    content: str
    cited: bool
    # The sentence the answer relies on, for the highlight.
    quote: str | None


class DemoAnswerOut(BaseModel):
    # Send it with the next question to stay in the same chat.
    conversation_id: UUID
    # False: `answer` is the fixed refusal.
    answerable: bool
    refusal_kind: RefusalKind | None
    answer: str
    language: Locale
    passages: list[DemoPassageOut]
    # What's left after this question.
    quota: DemoQuotaOut
