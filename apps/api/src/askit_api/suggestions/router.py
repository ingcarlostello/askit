from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant.service import AssistantService
from askit_api.businesses.dependencies import DASHBOARD_ERRORS, get_current_business
from askit_api.businesses.models import Business
from askit_api.chat.router import get_llm_provider
from askit_api.core.config import Settings, get_settings
from askit_api.core.db import get_session
from askit_api.core.errors import INVALID_REQUEST
from askit_api.core.i18n import Locale
from askit_api.llm.base import LlmProvider
from askit_api.llm.pricing import PEAK_PRICES
from askit_api.suggestions.schemas import GeneratedQuestionsOut, SuggestedQuestionsOut
from askit_api.suggestions.service import SuggestionsService

router = APIRouter(prefix="/suggested-questions", tags=["suggested questions"])


def get_suggestions_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    llm: Annotated[LlmProvider, Depends(get_llm_provider)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> SuggestionsService:
    return SuggestionsService(
        session,
        llm,
        prices=PEAK_PRICES[settings.deepseek_model],
        owner_questions=AssistantService(session),
    )


CurrentBusiness = Annotated[Business, Depends(get_current_business)]
Service = Annotated[SuggestionsService, Depends(get_suggestions_service)]


@router.get("", responses=DASHBOARD_ERRORS | INVALID_REQUEST)
async def get_suggested_questions(
    business: CurrentBusiness, service: Service, locale: Annotated[Locale, Query()]
) -> SuggestedQuestionsOut:
    """Up to four questions for Test my bot (design 2b), in `locale`: the ones
    the owner wrote in the Assistant, or else the ones the business's documents
    answer. The model writes those again the first time they're asked for after
    the documents change, so that call takes a few seconds. Empty without ready
    documents, when the model couldn't be reached, or when the owner wants none."""
    questions = await service.suggested_questions(business.id, locale)
    return SuggestedQuestionsOut(questions=questions)


@router.get("/generated", responses=DASHBOARD_ERRORS)
async def get_generated_questions(
    business: CurrentBusiness, service: Service
) -> GeneratedQuestionsOut:
    """Askit's own suggestions in both languages, for the Assistant's editor
    (design 2d), whether or not the owner wrote theirs. Written by the model
    the first time after the documents change, as above."""
    return GeneratedQuestionsOut(questions=await service.generated(business.id))
