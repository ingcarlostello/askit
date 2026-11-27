from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses.dependencies import DASHBOARD_ERRORS, get_current_business
from askit_api.businesses.models import Business
from askit_api.conversations.constants import CURSOR_PATTERN, ConversationChannel
from askit_api.conversations.schemas import AnswerFilter, ConversationListOut, ConversationOut
from askit_api.conversations.service import ConversationsService
from askit_api.core.db import get_session
from askit_api.core.errors import INVALID_REQUEST, ErrorResponse

router = APIRouter(prefix="/conversations", tags=["conversations"])

# Any: FastAPI's `responses` mapping is untyped.
_NOT_FOUND: dict[int | str, dict[str, Any]] = {
    404: {"model": ErrorResponse, "description": "CONVERSATION_NOT_FOUND"}
}


def get_conversations_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ConversationsService:
    return ConversationsService(session)


CurrentBusiness = Annotated[Business, Depends(get_current_business)]
Service = Annotated[ConversationsService, Depends(get_conversations_service)]


@router.get("", responses=DASHBOARD_ERRORS | INVALID_REQUEST)
async def list_conversations(
    business: CurrentBusiness,
    service: Service,
    channel: Annotated[ConversationChannel | None, Query()] = None,
    answer: Annotated[AnswerFilter | None, Query()] = None,
    before: Annotated[str | None, Query(pattern=CURSOR_PATTERN)] = None,
) -> ConversationListOut:
    """A page of the business's conversations, the most recent first, optionally
    only one channel's, or only those with a question answered, not documented
    or off topic. The next page is asked for with the page's `next_cursor`."""
    return await service.list(business.id, channel=channel, answer=answer, before=before)


@router.get("/{conversation_id}", responses=DASHBOARD_ERRORS | _NOT_FOUND | INVALID_REQUEST)
async def get_conversation(
    conversation_id: UUID, business: CurrentBusiness, service: Service
) -> ConversationOut:
    """A conversation's questions in order, each with its answer and citations."""
    return await service.get(business.id, conversation_id)
