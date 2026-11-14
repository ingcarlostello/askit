from typing import Annotated

from fastapi import APIRouter, Depends

from askit_api.assistant.router import get_assistant_service
from askit_api.assistant.service import AssistantService
from askit_api.businesses.dependencies import DASHBOARD_ERRORS, get_current_business
from askit_api.businesses.models import Business
from askit_api.businesses.schemas import BusinessOut

router = APIRouter(prefix="/businesses", tags=["businesses"])


@router.get("/me", responses=DASHBOARD_ERRORS)
async def get_my_business(
    business: Annotated[Business, Depends(get_current_business)],
    assistant: Annotated[AssistantService, Depends(get_assistant_service)],
) -> BusinessOut:
    """The signed-in owner's business, created on the first call, with the name
    written in the Assistant. The web's dashboard asks it first: an account off
    the owner list gets 403."""
    return BusinessOut(
        id=business.id,
        created_at=business.created_at,
        name=await assistant.business_name(business.id),
    )
