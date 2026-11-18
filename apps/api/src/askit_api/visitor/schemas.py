from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints

from askit_api.assistant.schemas import ContactChannelOut
from askit_api.chat.constants import QUESTION_MAX_CHARS
from askit_api.conversations.schemas import RefusalKind
from askit_api.core.i18n import Locale
from askit_api.demo.schemas import DemoPassageOut
from askit_api.visitor.constants import VISITOR_TOKEN_MAX_LENGTH


class LinkOut(BaseModel):
    """What a link's page shows before any question (design 2e), in the page's
    language, or in the other one when the owner wrote only that (plan, 5.6)."""

    name: str
    greeting: str | None
    suggested_questions: list[str]
    # For the button under a "not in the documents" reply.
    contact: ContactChannelOut | None


class LinkQuestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=QUESTION_MAX_CHARS)
    ]
    # The page's language: the refusal's when the question's is unknown.
    locale: Locale
    # The link chat to continue; none starts a new one.
    conversation_id: UUID | None = None
    # From the visitor's cookie or the page; none for a new visitor.
    visitor_token: Annotated[str, StringConstraints(max_length=VISITOR_TOKEN_MAX_LENGTH)] | None = (
        None
    )


class LinkAnswerOut(BaseModel):
    # Send it with the next question to stay in the same chat.
    conversation_id: UUID
    # False: `answer` is the fixed refusal.
    answerable: bool
    refusal_kind: RefusalKind | None
    answer: str
    language: Locale
    # As the demo shows them: no relevance or cost (design 2c).
    passages: list[DemoPassageOut]
    # The same token while it lasts, for the visitor's cookie and the page's
    # memory (ADR 0008).
    visitor_token: str
    visitor_token_expires_at: datetime
