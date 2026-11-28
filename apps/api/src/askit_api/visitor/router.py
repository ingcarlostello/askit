from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Path, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant.service import AssistantService
from askit_api.billing.service import BillingRules, BillingService
from askit_api.businesses.constants import PUBLIC_KEY_LENGTH, PUBLIC_SLUG_MAX_LENGTH
from askit_api.channels.constants import ORIGIN_MAX_LENGTH
from askit_api.chat.answering import AnswerService, answer_config_from
from askit_api.chat.router import get_llm_provider
from askit_api.conversations.service import ConversationsService
from askit_api.core.config import Settings, get_settings
from askit_api.core.db import get_session
from askit_api.core.errors import ErrorResponse
from askit_api.core.i18n import Locale
from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.core.security import get_client_ip, require_internal_caller
from askit_api.documents.router import get_embedding_provider
from askit_api.embeddings.base import EmbeddingProvider
from askit_api.limits.dependencies import (
    LimitWarningQueue,
    get_limit_warning_queue,
    get_now,
    get_spam_guard,
)
from askit_api.limits.spam import SpamGuard
from askit_api.llm.base import LlmProvider
from askit_api.llm.pricing import PEAK_PRICES
from askit_api.suggestions.service import SuggestionsService
from askit_api.uncovered.service import UncoveredRecorder
from askit_api.visitor.channel_specs import link_spec
from askit_api.visitor.schemas import (
    LinkAnswerOut,
    LinkOut,
    LinkQuestionRequest,
    WidgetFrameOut,
    WidgetPageOut,
    WidgetQuestionRequest,
)
from askit_api.visitor.service import VisitorRules, VisitorService

# Only askit.site's server calls these, with the internal secret and the
# visitor's IP: never a browser, never with a Clerk token (ADRs 0008 and 0009).
router = APIRouter(
    prefix="/visitor/link", tags=["visitor"], dependencies=[Depends(require_internal_caller)]
)
widget_router = APIRouter(
    prefix="/visitor/widget", tags=["visitor"], dependencies=[Depends(require_internal_caller)]
)

# Any: FastAPI's `responses` mapping is untyped.
_PAGE_RESPONSES: dict[int | str, dict[str, Any]] = {
    401: {"model": ErrorResponse, "description": "Missing internal secret"},
    403: {"model": ErrorResponse, "description": "CHAT_NOT_AVAILABLE"},
    404: {"model": ErrorResponse, "description": "LINK_NOT_FOUND"},
    422: {"model": ErrorResponse, "description": "VALIDATION_ERROR"},
}
_ASK_RESPONSES: dict[int | str, dict[str, Any]] = {
    **_PAGE_RESPONSES,
    404: {"model": ErrorResponse, "description": "LINK_NOT_FOUND, CONVERSATION_NOT_FOUND"},
    429: {"model": ErrorResponse, "description": "SPAM_BLOCKED, RATE_LIMITED"},
}
_FRAME_RESPONSES: dict[int | str, dict[str, Any]] = {
    **_PAGE_RESPONSES,
    404: {"model": ErrorResponse, "description": "WIDGET_NOT_FOUND"},
}
_WIDGET_PAGE_RESPONSES: dict[int | str, dict[str, Any]] = {
    **_FRAME_RESPONSES,
    403: {"model": ErrorResponse, "description": "CHAT_NOT_AVAILABLE, SITE_NOT_ALLOWED"},
}
_WIDGET_ASK_RESPONSES: dict[int | str, dict[str, Any]] = {
    **_ASK_RESPONSES,
    403: {
        "model": ErrorResponse,
        "description": "CHAT_NOT_AVAILABLE, SITE_NOT_ALLOWED, EMBED_TOKEN_EXPIRED",
    },
    404: {"model": ErrorResponse, "description": "WIDGET_NOT_FOUND, CONVERSATION_NOT_FOUND"},
}


def get_link_rate_limiter(request: Request) -> SlidingWindowRateLimiter:
    """The per-IP backup of each business, for its link and its widget together."""
    limiter: SlidingWindowRateLimiter = request.app.state.link_rate_limiter
    return limiter


def get_visitor_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    embeddings: Annotated[EmbeddingProvider, Depends(get_embedding_provider)],
    llm: Annotated[LlmProvider, Depends(get_llm_provider)],
    settings: Annotated[Settings, Depends(get_settings)],
    rate_limiter: Annotated[SlidingWindowRateLimiter, Depends(get_link_rate_limiter)],
    spam_guard: Annotated[SpamGuard, Depends(get_spam_guard)],
    warnings: Annotated[LimitWarningQueue, Depends(get_limit_warning_queue)],
) -> VisitorService:
    assistant = AssistantService(session)
    config = answer_config_from(settings)
    return VisitorService(
        session,
        AnswerService(session, embeddings, llm, config, voices=assistant),
        ConversationsService(session),
        assistant=assistant,
        suggestions=SuggestionsService(
            session, llm, prices=PEAK_PRICES[settings.deepseek_model], owner_questions=assistant
        ),
        billing=BillingService(session, BillingRules.from_settings(settings)),
        uncovered=UncoveredRecorder(session),
        warnings=warnings,
        spam_guard=spam_guard,
        rate_limiter=rate_limiter,
        rules=VisitorRules(
            monthly_limit=settings.monthly_question_limit,
            token_secret=settings.visitor_token_secret.get_secret_value().encode(),
        ),
    )


Slug = Annotated[str, Path(max_length=PUBLIC_SLUG_MAX_LENGTH)]
Key = Annotated[str, Path(max_length=PUBLIC_KEY_LENGTH)]
Service = Annotated[VisitorService, Depends(get_visitor_service)]
ClientIp = Annotated[str | None, Depends(get_client_ip)]
Now = Annotated[datetime, Depends(get_now)]


@router.get("/{slug}", responses=_PAGE_RESPONSES)
async def get_link(
    slug: Slug, locale: Annotated[Locale, Query()], service: Service, now: Now
) -> LinkOut:
    """A link's page before any question (design 2e): the business's name,
    greeting, suggested questions and channel, in the page's language, and its
    logo and color. Never asks the model: only questions already written show."""
    return await service.page(link_spec(slug), locale, now)


@router.post("/{slug}/questions", responses=_ASK_RESPONSES)
async def ask_link_question(
    slug: Slug, body: LinkQuestionRequest, service: Service, client_ip: ClientIp, now: Now
) -> LinkAnswerOut:
    """A visitor's question to a business's link. Too many messages in a row
    are turned away first and count toward nothing (SPAM_BLOCKED). Every reply
    counts toward the business's month, refusals included, and one that fails
    on Askit's side is given back. Stored in the link channel, with no visitor
    data: the visitor token comes back to keep, and is never stored."""
    return await service.ask(link_spec(slug), client_ip, body, now)


@widget_router.get("/{key}/frame", responses=_FRAME_RESPONSES)
async def get_widget_frame(key: Key, service: Service, now: Now) -> WidgetFrameOut:
    """What askit.site needs around a widget's window (plan, 8.3d): the bubble's
    name, color and corner, and the sites the window may show on. Only while
    the widget answers: on, with sites, a name, its owner with access and
    questions left this period; CHAT_NOT_AVAILABLE otherwise, the same for
    every reason."""
    return await service.widget_frame(key, now)


@widget_router.get("/{key}", responses=_WIDGET_PAGE_RESPONSES)
async def get_widget(
    key: Key,
    locale: Annotated[Locale, Query()],
    site: Annotated[str, Query(max_length=ORIGIN_MAX_LENGTH)],
    service: Service,
    now: Now,
) -> WidgetPageOut:
    """The widget's window before any question (design 2f), on `site`, the
    origin of the page that hosts it: the link's page, and an embed token tied
    to this widget and that site, valid 12 hours. A site off the list gets
    SITE_NOT_ALLOWED."""
    return await service.widget_page(key, site, locale, now)


@widget_router.post("/{key}/questions", responses=_WIDGET_ASK_RESPONSES)
async def ask_widget_question(
    key: Key, body: WidgetQuestionRequest, service: Service, client_ip: ClientIp, now: Now
) -> LinkAnswerOut:
    """A visitor's question from a widget's window, in the link's order. Its
    embed token is checked with the channel: EMBED_TOKEN_EXPIRED when it isn't
    valid for this widget, SITE_NOT_ALLOWED when its site left the list.
    Neither counts toward the month. Stored in the widget channel, with no
    visitor data and not the site."""
    return await service.ask_widget(key, client_ip, body, now)
