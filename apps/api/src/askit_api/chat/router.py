from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant.service import AssistantService
from askit_api.businesses.dependencies import DASHBOARD_ERRORS, get_current_business
from askit_api.businesses.models import Business
from askit_api.chat.answering import AnswerService, answer_config_from
from askit_api.chat.schemas import TestAnswerOut, TestQuestionRequest
from askit_api.chat.service import TestChatService
from askit_api.conversations.service import ConversationsService
from askit_api.core.config import Settings, get_settings
from askit_api.core.db import get_session
from askit_api.core.errors import INVALID_REQUEST, ErrorResponse
from askit_api.documents.router import get_embedding_provider
from askit_api.embeddings.base import EmbeddingProvider
from askit_api.limits.dependencies import get_now
from askit_api.limits.schemas import DailyQuotaOut
from askit_api.llm.base import LlmProvider

router = APIRouter(prefix="/chat", tags=["chat"])

# Any: FastAPI's `responses` mapping is untyped.
_RESPONSES: dict[int | str, dict[str, Any]] = (
    DASHBOARD_ERRORS
    | {404: {"model": ErrorResponse, "description": "CONVERSATION_NOT_FOUND"}}
    | {429: {"model": ErrorResponse, "description": "TEST_LIMIT_REACHED"}}
    | INVALID_REQUEST
)


def get_llm_provider(request: Request) -> LlmProvider:
    provider: LlmProvider = request.app.state.llm_provider
    return provider


def get_test_chat_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    embeddings: Annotated[EmbeddingProvider, Depends(get_embedding_provider)],
    llm: Annotated[LlmProvider, Depends(get_llm_provider)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> TestChatService:
    answers = AnswerService(
        session, embeddings, llm, answer_config_from(settings), voices=AssistantService(session)
    )
    return TestChatService(
        session,
        answers,
        ConversationsService(session),
        questions_per_day=settings.test_questions_per_day,
    )


CurrentBusiness = Annotated[Business, Depends(get_current_business)]
Service = Annotated[TestChatService, Depends(get_test_chat_service)]
Now = Annotated[datetime, Depends(get_now)]


@router.post("/test", responses=_RESPONSES)
async def ask_test_question(
    body: TestQuestionRequest, business: CurrentBusiness, service: Service, now: Now
) -> TestAnswerOut:
    """Test my bot: the owner asks the way a customer would. The answer cites
    the business's passages, or is the fixed refusal, with the business's name
    and contact channel from the Assistant; every passage the search found
    comes with its relevance. The question is stored in its test
    conversation, a new one without `conversation_id`. Each business asks up
    to TEST_QUESTIONS_PER_DAY a day, refusals included and a side-by-side
    question once; a question that fails on Askit's side is given back."""
    return await service.answer(business.id, body, now)


@router.get("/test/quota", responses=DASHBOARD_ERRORS)
async def get_test_quota(business: CurrentBusiness, service: Service, now: Now) -> DailyQuotaOut:
    """The business's test questions left today, and when they come back."""
    return await service.quota(business.id, now)
