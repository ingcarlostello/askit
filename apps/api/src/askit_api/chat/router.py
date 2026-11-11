from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses.dependencies import get_current_business
from askit_api.businesses.models import Business
from askit_api.chat.answering import AnswerConfig, AnswerService
from askit_api.chat.schemas import TestAnswerOut, TestQuestionRequest
from askit_api.chat.service import TestChatService
from askit_api.conversations.service import ConversationsService
from askit_api.core.config import Settings, get_settings
from askit_api.core.db import get_session
from askit_api.core.errors import ErrorResponse
from askit_api.documents.router import get_embedding_provider
from askit_api.embeddings.base import EmbeddingProvider
from askit_api.llm.base import LlmProvider
from askit_api.llm.pricing import PEAK_PRICES
from askit_api.retrieval.constants import DEFAULT_TOP_K

router = APIRouter(prefix="/chat", tags=["chat"])

# Any: FastAPI's `responses` mapping is untyped.
_RESPONSES: dict[int | str, dict[str, Any]] = {
    401: {"model": ErrorResponse, "description": "Missing or invalid session token"},
    404: {"model": ErrorResponse, "description": "CONVERSATION_NOT_FOUND"},
    422: {"model": ErrorResponse, "description": "VALIDATION_ERROR"},
}


def get_llm_provider(request: Request) -> LlmProvider:
    provider: LlmProvider = request.app.state.llm_provider
    return provider


def get_test_chat_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    embeddings: Annotated[EmbeddingProvider, Depends(get_embedding_provider)],
    llm: Annotated[LlmProvider, Depends(get_llm_provider)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> TestChatService:
    config = AnswerConfig(
        top_k=DEFAULT_TOP_K,
        similarity_threshold=settings.similarity_threshold,
        prices=PEAK_PRICES[settings.deepseek_model],
    )
    return TestChatService(
        AnswerService(session, embeddings, llm, config), ConversationsService(session)
    )


CurrentBusiness = Annotated[Business, Depends(get_current_business)]
Service = Annotated[TestChatService, Depends(get_test_chat_service)]


@router.post("/test", responses=_RESPONSES)
async def ask_test_question(
    body: TestQuestionRequest, business: CurrentBusiness, service: Service
) -> TestAnswerOut:
    """Test my bot: the owner asks the way a customer would. The answer cites
    the business's passages, or is the fixed refusal; every passage the search
    found comes with its relevance. The question is stored in its test
    conversation, a new one without `conversation_id`. A test question counts
    toward no limit."""
    return await service.answer(business.id, body)
