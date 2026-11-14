from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant.schemas import AssistantIn, AssistantOut
from askit_api.assistant.service import AssistantService
from askit_api.businesses.dependencies import DASHBOARD_ERRORS, get_current_business
from askit_api.businesses.models import Business
from askit_api.core.db import get_session
from askit_api.core.errors import INVALID_REQUEST

router = APIRouter(prefix="/assistant", tags=["assistant"])


def get_assistant_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AssistantService:
    return AssistantService(session)


CurrentBusiness = Annotated[Business, Depends(get_current_business)]
Service = Annotated[AssistantService, Depends(get_assistant_service)]


@router.get("", responses=DASHBOARD_ERRORS)
async def get_assistant(business: CurrentBusiness, service: Service) -> AssistantOut:
    """The Assistant's settings (design 2d), all null until the first save, and
    the replies a customer gets with them, for the preview."""
    return await service.get(business.id)


@router.put("", responses=DASHBOARD_ERRORS | INVALID_REQUEST)
async def save_assistant(
    body: AssistantIn, business: CurrentBusiness, service: Service
) -> AssistantOut:
    """Saves everything the Assistant's form holds at once. Texts are trimmed,
    and a blank one is stored as null. A 422 names the fields to check: a text
    too long or with hidden characters, or a contact value that isn't what its
    kind asks for."""
    return await service.save(business.id, body)
