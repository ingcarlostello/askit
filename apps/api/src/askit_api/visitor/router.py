from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Path, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant.service import AssistantService
from askit_api.businesses.constants import PUBLIC_SLUG_MAX_LENGTH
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
from askit_api.limits.dependencies import get_now, get_spam_guard
from askit_api.limits.spam import SpamGuard
from askit_api.llm.base import LlmProvider
from askit_api.llm.pricing import PEAK_PRICES
from askit_api.suggestions.service import SuggestionsService
from askit_api.visitor.channel_specs import LINK_SPEC
from askit_api.visitor.schemas import LinkAnswerOut, LinkOut, LinkQuestionRequest
from askit_api.visitor.service import VisitorRules, VisitorService

# Only askit.site's server calls these, with the internal secret and the
# visitor's IP: never a browser, never with a Clerk token (ADR 0008).
router = APIRouter(
    prefix="/visitor/link", tags=["visitor"], dependencies=[Depends(require_internal_caller)]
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


def get_link_rate_limiter(request: Request) -> SlidingWindowRateLimiter:
    limiter: SlidingWindowRateLimiter = request.app.state.link_rate_limiter
    return limiter


def get_link_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    embeddings: Annotated[EmbeddingProvider, Depends(get_embedding_provider)],
    llm: Annotated[LlmProvider, Depends(get_llm_provider)],
    settings: Annotated[Settings, Depends(get_settings)],
    rate_limiter: Annotated[SlidingWindowRateLimiter, Depends(get_link_rate_limiter)],
    spam_guard: Annotated[SpamGuard, Depends(get_spam_guard)],
) -> VisitorService:
    assistant = AssistantService(session)
    config = answer_config_from(settings)
    return VisitorService(
        session,
        AnswerService(session, embeddings, llm, config, voices=assistant),
        ConversationsService(session),
        spec=LINK_SPEC,
        assistant=assistant,
        suggestions=SuggestionsService(
            session, llm, prices=PEAK_PRICES[settings.deepseek_model], owner_questions=assistant
        ),
        spam_guard=spam_guard,
        rate_limiter=rate_limiter,
        rules=VisitorRules(
            monthly_limit=settings.monthly_question_limit,
            owner_ids=frozenset(settings.dashboard_owner_ids),
            token_secret=settings.visitor_token_secret.get_secret_value().encode(),
        ),
    )


Slug = Annotated[str, Path(max_length=PUBLIC_SLUG_MAX_LENGTH)]
Service = Annotated[VisitorService, Depends(get_link_service)]
Now = Annotated[datetime, Depends(get_now)]


@router.get("/{slug}", responses=_PAGE_RESPONSES)
async def get_link(
    slug: Slug, locale: Annotated[Locale, Query()], service: Service, now: Now
) -> LinkOut:
    """A link's page before any question (design 2e): the business's name,
    greeting, suggested questions and channel, in the page's language. Never
    asks the model: only questions already written show."""
    return await service.page(slug, locale, now)


@router.post("/{slug}/questions", responses=_ASK_RESPONSES)
async def ask_link_question(
    slug: Slug,
    body: LinkQuestionRequest,
    service: Service,
    client_ip: Annotated[str | None, Depends(get_client_ip)],
    now: Now,
) -> LinkAnswerOut:
    """A visitor's question to a business's link. Too many messages in a row
    are turned away first and count toward nothing (SPAM_BLOCKED). Every reply
    counts toward the business's month, refusals included, and one that fails
    on Askit's side is given back. Stored in the link channel, with no visitor
    data: the visitor token comes back to keep, and is never stored."""
    return await service.ask(slug, client_ip, body, now)
