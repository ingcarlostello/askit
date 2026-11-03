from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.core.db import get_session
from askit_api.core.errors import ErrorResponse
from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.core.security import get_client_ip, require_internal_caller
from askit_api.waitlist.schemas import JoinWaitlistRequest
from askit_api.waitlist.service import WaitlistService

router = APIRouter(prefix="/waitlist", tags=["waitlist"])


def get_rate_limiter(request: Request) -> SlidingWindowRateLimiter:
    rate_limiter: SlidingWindowRateLimiter = request.app.state.waitlist_rate_limiter
    return rate_limiter


def get_waitlist_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    rate_limiter: Annotated[SlidingWindowRateLimiter, Depends(get_rate_limiter)],
) -> WaitlistService:
    return WaitlistService(session, rate_limiter)


@router.post(
    "",
    status_code=status.HTTP_202_ACCEPTED,
    response_class=Response,
    dependencies=[Depends(require_internal_caller)],
    responses={
        401: {"model": ErrorResponse, "description": "Missing or wrong internal secret"},
        422: {"model": ErrorResponse, "description": "Invalid fields (VALIDATION_ERROR)"},
        429: {"model": ErrorResponse, "description": "Too many sign-ups from this IP"},
    },
)
async def join_waitlist(
    body: JoinWaitlistRequest,
    service: Annotated[WaitlistService, Depends(get_waitlist_service)],
    client_ip: Annotated[str | None, Depends(get_client_ip)],
) -> Response:
    """Called by the web server only. Same 202 for a new and an existing email."""
    await service.join(body, client_ip, now=datetime.now(UTC))
    return Response(status_code=status.HTTP_202_ACCEPTED)
