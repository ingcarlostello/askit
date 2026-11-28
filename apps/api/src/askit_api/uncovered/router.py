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
from askit_api.documents.router import (
    ProcessingQueue,
    get_documents_service,
    get_processing_queue,
)
from askit_api.documents.service import DocumentsService
from askit_api.limits.dependencies import get_now
from askit_api.uncovered.constants import GroupStatus
from askit_api.uncovered.schemas import (
    AnswerRequest,
    GroupListOut,
    GroupOut,
    HourCountsOut,
    StateRequest,
)
from askit_api.uncovered.service import UncoveredService

router = APIRouter(prefix="/uncovered-questions", tags=["uncovered-questions"])

# Any: FastAPI's `responses` mapping is untyped.
_NOT_FOUND: dict[int | str, dict[str, Any]] = {
    404: {"model": ErrorResponse, "description": "UNCOVERED_GROUP_NOT_FOUND"}
}
_CHANGED: dict[int | str, dict[str, Any]] = {
    409: {"model": ErrorResponse, "description": "UNCOVERED_GROUP_CHANGED"}
}
_ANSWER_REJECTED: dict[int | str, dict[str, Any]] = {
    409: {
        "model": ErrorResponse,
        "description": "UNCOVERED_GROUP_CHANGED or STORAGE_LIMIT_REACHED",
    }
}


def get_uncovered_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    documents: Annotated[DocumentsService, Depends(get_documents_service)],
) -> UncoveredService:
    return UncoveredService(session, documents)


CurrentBusiness = Annotated[Business, Depends(get_current_business)]
Service = Annotated[UncoveredService, Depends(get_uncovered_service)]
Documents = Annotated[DocumentsService, Depends(get_documents_service)]
Queue = Annotated[ProcessingQueue, Depends(get_processing_queue)]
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
    most asked first; each list's open groups, for the tabs; and whether the
    business has any group yet. `since` may be at most 91 days back."""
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
    group_id: UUID,
    business: CurrentBusiness,
    service: Service,
    documents: Documents,
    queue: Queue,
) -> GroupOut:
    """A group with all its questions: how it was asked, where, and how it was
    resolved. As when listing documents, those whose processing was lost are
    queued again first (ADR 0003), so an FAQ the detail waits for gets done."""
    for document_id in await documents.requeue_stuck(business.id):
        queue.add(business.id, document_id)
    return await service.get(business.id, group_id)


@router.post(
    "/{group_id}/answer",
    responses=DASHBOARD_ERRORS | _NOT_FOUND | _ANSWER_REJECTED | INVALID_REQUEST,
)
async def answer_uncovered_group(
    group_id: UUID,
    body: AnswerRequest,
    business: CurrentBusiness,
    service: Service,
    queue: Queue,
) -> GroupOut:
    """Saves the answer as an FAQ in the business's documents and resolves the
    group with it; the FAQ is processed after the response. Only an open group
    is answered."""
    answered = await service.answer(
        business.id, group_id, question=body.question, answer=body.answer
    )
    queue.add(business.id, answered.faq_document_id)
    return answered.group


@router.post(
    "/{group_id}/state", responses=DASHBOARD_ERRORS | _NOT_FOUND | _CHANGED | INVALID_REQUEST
)
async def change_uncovered_group_state(
    group_id: UUID, body: StateRequest, business: CurrentBusiness, service: Service
) -> GroupOut:
    """Dismisses, restores, marks as covered, reopens or moves the group (with
    `kind`, the list it goes to). An action whose status the group already has
    changes nothing; one that no longer applies to its status is a 409."""
    return await service.change_state(business.id, group_id, action=body.action, kind=body.kind)
