from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints

from askit_api.assistant.schemas import ContactChannelOut
from askit_api.channels.constants import WidgetPosition
from askit_api.chat.constants import QUESTION_MAX_CHARS
from askit_api.conversations.schemas import RefusalKind
from askit_api.core.i18n import Locale
from askit_api.demo.schemas import DemoPassageOut
from askit_api.visitor.constants import EMBED_TOKEN_MAX_LENGTH, VISITOR_TOKEN_MAX_LENGTH


class LogoOut(BaseModel):
    """askit.site serves it at /logos/<public_key>?v=<version> (plan, 8.3c)."""

    public_key: str
    version: str


class LinkOut(BaseModel):
    """What a channel's page shows before any question (designs 2e and 2f), in
    the page's language, or in the other one when the owner wrote only that
    (plan, 5.6)."""

    name: str
    greeting: str | None
    suggested_questions: list[str]
    # For the button under a "not in the documents" reply.
    contact: ContactChannelOut | None
    # Null without a logo: the business's initials show.
    logo: LogoOut | None
    # #rrggbb: the send button's color (design 2f).
    color: str


class WidgetPageOut(LinkOut):
    """The widget's window: its page, and the embed token every question
    carries, tied to this widget and the site that hosts it (plan, 8.3d)."""

    embed_token: str
    embed_token_expires_at: datetime


class WidgetFrameOut(BaseModel):
    """What askit.site needs around a widget's window (plan, 8.3d): the bubble's
    name, color and corner for the loader, and the sites the window may show
    on, for the embed page's frame-ancestors."""

    name: str
    color: str
    position: WidgetPosition
    allowed_origins: list[str]


class LinkQuestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=QUESTION_MAX_CHARS)
    ]
    # The page's language: the refusal's when the question's is unknown.
    locale: Locale
    # The chat to continue in this channel; none starts a new one.
    conversation_id: UUID | None = None
    # From the visitor's cookie or the page; none for a new visitor.
    visitor_token: Annotated[str, StringConstraints(max_length=VISITOR_TOKEN_MAX_LENGTH)] | None = (
        None
    )


class WidgetQuestionRequest(LinkQuestionRequest):
    # From the window's page (WidgetPageOut).
    embed_token: Annotated[str, StringConstraints(max_length=EMBED_TOKEN_MAX_LENGTH)]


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
