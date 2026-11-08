from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses.dependencies import get_current_business
from askit_api.businesses.models import Business
from askit_api.chat.router import get_llm_provider
from askit_api.core.config import Settings, get_settings
from askit_api.core.db import get_session
from askit_api.core.errors import ErrorResponse
from askit_api.core.i18n import Locale
from askit_api.llm.base import LlmProvider
from askit_api.llm.pricing import PEAK_PRICES
from askit_api.suggestions.schemas import SuggestedQuestionsOut
from askit_api.suggestions.service import SuggestionsService

router = APIRouter(prefix="/suggested-questions", tags=["suggested questions"])

# Any: FastAPI's `responses` mapping is untyped.
_RESPONSES: dict[int | str, dict[str, Any]] = {
    401: {"model": ErrorResponse, "description": "Missing or invalid session token"},
    422: {"model": ErrorResponse, "description": "VALIDATION_ERROR"},
}


def get_suggestions_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    llm: Annotated[LlmProvider, Depends(get_llm_provider)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> SuggestionsService:
    return SuggestionsService(session, llm, prices=PEAK_PRICES[settings.deepseek_model])


CurrentBusiness = Annotated[Business, Depends(get_current_business)]
Service = Annotated[SuggestionsService, Depends(get_suggestions_service)]


@router.get("", responses=_RESPONSES)
async def get_suggested_questions(
    business: CurrentBusiness, service: Service, locale: Annotated[Locale, Query()]
) -> SuggestedQuestionsOut:
    """Up to four questions the business's documents answer, in `locale`, for
    Test my bot (design 2b). The model writes them again the first time
    they're asked for after the documents change, so that call takes a few
    seconds. Empty without ready documents, or when the model couldn't be
    reached."""
    questions = await service.suggested_questions(business.id, locale)
    return SuggestedQuestionsOut(questions=questions)
