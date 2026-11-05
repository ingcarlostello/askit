from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses.schemas import BusinessOut
from askit_api.businesses.service import BusinessService
from askit_api.core.auth import AuthenticatedUser, get_current_user
from askit_api.core.db import get_session
from askit_api.core.errors import ErrorResponse

router = APIRouter(prefix="/businesses", tags=["businesses"])


def get_business_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> BusinessService:
    return BusinessService(session)


@router.get(
    "/me",
    responses={401: {"model": ErrorResponse, "description": "Missing or invalid session token"}},
)
async def get_my_business(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[BusinessService, Depends(get_business_service)],
) -> BusinessOut:
    """The signed-in owner's business, created on the first call."""
    business = await service.ensure_for_owner(user.user_id)
    return BusinessOut(id=business.id, created_at=business.created_at)
