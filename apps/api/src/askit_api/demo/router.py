from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant.service import AssistantService
from askit_api.chat.answering import AnswerService, answer_config_from
from askit_api.chat.router import get_llm_provider
from askit_api.conversations.service import ConversationsService
from askit_api.core.auth import AuthenticatedUser, get_current_user
from askit_api.core.config import Settings, get_settings
from askit_api.core.db import get_session
from askit_api.core.errors import ErrorResponse
from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.core.security import get_client_ip, require_internal_caller
from askit_api.demo.schemas import DemoAnswerOut, DemoOut, DemoQuestionRequest
from askit_api.demo.service import DemoService
from askit_api.documents.router import get_embedding_provider
from askit_api.embeddings.base import EmbeddingProvider
from askit_api.limits.dependencies import get_now, get_spam_guard
from askit_api.limits.spam import SpamGuard
from askit_api.llm.base import LlmProvider
from askit_api.uncovered.service import UncoveredRecorder

router = APIRouter(tags=["demo"])

# Any: FastAPI's `responses` mapping is untyped.
_ASK_RESPONSES: dict[int | str, dict[str, Any]] = {
    401: {"model": ErrorResponse, "description": "Missing session token or internal secret"},
    404: {"model": ErrorResponse, "description": "DEMO_BUSINESS_NOT_FOUND, CONVERSATION_NOT_FOUND"},
    422: {"model": ErrorResponse, "description": "VALIDATION_ERROR"},
    429: {"model": ErrorResponse, "description": "SPAM_BLOCKED, RATE_LIMITED, DEMO_LIMIT_REACHED"},
}


def get_demo_rate_limiter(request: Request) -> SlidingWindowRateLimiter:
    limiter: SlidingWindowRateLimiter = request.app.state.demo_rate_limiter
    return limiter


def get_demo_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    embeddings: Annotated[EmbeddingProvider, Depends(get_embedding_provider)],
    llm: Annotated[LlmProvider, Depends(get_llm_provider)],
    settings: Annotated[Settings, Depends(get_settings)],
    rate_limiter: Annotated[SlidingWindowRateLimiter, Depends(get_demo_rate_limiter)],
    spam_guard: Annotated[SpamGuard, Depends(get_spam_guard)],
) -> DemoService:
    return DemoService(
        session,
        AnswerService(
            session,
            embeddings,
            llm,
            answer_config_from(settings),
            voices=AssistantService(session),
        ),
        ConversationsService(session),
        uncovered=UncoveredRecorder(session),
        rate_limiter=rate_limiter,
        spam_guard=spam_guard,
        questions_per_day=settings.demo_questions_per_day,
    )


CurrentUser = Annotated[AuthenticatedUser, Depends(get_current_user)]
Service = Annotated[DemoService, Depends(get_demo_service)]
Now = Annotated[datetime, Depends(get_now)]


@router.get("/demo", responses={401: {"model": ErrorResponse}})
async def get_demo(user: CurrentUser, service: Service, now: Now) -> DemoOut:
    """The demo businesses, and the signed-in account's questions left today."""
    return await service.overview(user.user_id, now)


@router.post(
    "/chat/demo",
    dependencies=[Depends(require_internal_caller)],
    responses=_ASK_RESPONSES,
)
async def ask_demo_question(
    body: DemoQuestionRequest,
    user: CurrentUser,
    service: Service,
    client_ip: Annotated[str | None, Depends(get_client_ip)],
    now: Now,
) -> DemoAnswerOut:
    """The public demo: anyone signed in asks a demo business. The web server
    calls it with the internal secret and the visitor's IP; each account asks
    up to DEMO_QUESTIONS_PER_DAY questions a day, refusals included, and a
    question that fails on Askit's side is given back. Too many messages in a
    row are turned away first, and count toward nothing (SPAM_BLOCKED). Stored
    in the demo channel, with no visitor data."""
    return await service.ask(user.user_id, client_ip, body, now)
