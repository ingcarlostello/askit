from datetime import datetime
from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import AwareDatetime
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses.dependencies import DASHBOARD_ERRORS, get_current_business
from askit_api.businesses.models import Business
from askit_api.conversations.schemas import RefusalKind
from askit_api.core.db import get_session
from askit_api.core.errors import INVALID_REQUEST, ErrorResponse
from askit_api.limits.dependencies import get_now
from askit_api.uncovered.constants import GroupStatus
from askit_api.uncovered.schemas import GroupListOut, GroupOut, HourCountsOut
from askit_api.uncovered.service import UncoveredService

router = APIRouter(prefix="/uncovered-questions", tags=["uncovered-questions"])

# Any: FastAPI's `responses` mapping is untyped.
_NOT_FOUND: dict[int | str, dict[str, Any]] = {
    404: {"model": ErrorResponse, "description": "UNCOVERED_GROUP_NOT_FOUND"}
}


def get_uncovered_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UncoveredService:
    return UncoveredService(session)


CurrentBusiness = Annotated[Business, Depends(get_current_business)]
Service = Annotated[UncoveredService, Depends(get_uncovered_service)]
Now = Annotated[datetime, Depends(get_now)]
Kind = Annotated[RefusalKind, Query()]
# The period's start: the web sends the start of the owner's first local day of
# the period, so the list and the map count the same days (plan, 8.5b1).
Since = Annotated[AwareDatetime, Query()]


@router.get("", responses=DASHBOARD_ERRORS | INVALID_REQUEST)
async def list_uncovered_groups(
    business: CurrentBusiness,
    service: Service,
    now: Now,
    since: Since,
    kind: Kind = "not_documented",
    status: Annotated[GroupStatus, Query()] = "open",
) -> GroupListOut:
    """One list's groups with a question asked since `since`, in a status, the
    most asked first, and each list's open groups, for the tabs. `since` may be
    at most 91 days back."""
    return await service.list(business.id, kind=kind, status=status, since=since, now=now)


@router.get("/hours", responses=DASHBOARD_ERRORS | INVALID_REQUEST)
async def count_uncovered_questions_by_hour(
    business: CurrentBusiness,
    service: Service,
    now: Now,
    since: Since,
    kind: Kind = "not_documented",
) -> HourCountsOut:
    """One list's questions per hour since `since`, in every status, for the
    map: the web adds them into the owner's local days."""
    return await service.hours(business.id, kind=kind, since=since, now=now)


@router.get("/{group_id}", responses=DASHBOARD_ERRORS | _NOT_FOUND | INVALID_REQUEST)
async def get_uncovered_group(
    group_id: UUID, business: CurrentBusiness, service: Service
) -> GroupOut:
    """A group with all its questions: how it was asked, where, and how it was
    resolved."""
    return await service.get(business.id, group_id)
