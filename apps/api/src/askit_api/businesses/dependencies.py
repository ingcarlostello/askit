from typing import Annotated, Any, Final

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses.exceptions import DashboardNotAvailableError
from askit_api.businesses.models import Business
from askit_api.businesses.service import BusinessService
from askit_api.core.auth import AuthenticatedUser, get_current_user
from askit_api.core.config import Settings, get_settings
from askit_api.core.db import bind_business, get_session
from askit_api.core.errors import ErrorResponse

# Any: FastAPI's `responses` mapping is untyped. What every dashboard endpoint
# can answer before its own work, for its OpenAPI.
DASHBOARD_ERRORS: Final[dict[int | str, dict[str, Any]]] = {
    401: {"model": ErrorResponse, "description": "Missing or invalid session token"},
    403: {"model": ErrorResponse, "description": "DASHBOARD_NOT_AVAILABLE"},
}


async def get_dashboard_owner(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AuthenticatedUser:
    """Dependency for dashboard endpoints: the signed-in user, if the dashboard
    is open to them. Until the Pro subscription (plan, Phase 8) only the
    accounts in DASHBOARD_OWNER_IDS have one; anyone else, a demo visitor, is
    turned away before a business is created for them (plan, 7g)."""
    if user.user_id not in settings.dashboard_owner_ids:
        raise DashboardNotAvailableError()
    return user


async def get_current_business(
    user: Annotated[AuthenticatedUser, Depends(get_dashboard_owner)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> Business:
    """Dependency for dashboard endpoints: the signed-in owner's business, with
    the request's session scoped to it, so Row-Level Security only shows its
    rows from here on (ADR 0001). No business id ever comes from the client."""
    business = await BusinessService(session).ensure_for_owner(user.user_id)
    await bind_business(session, business.id)
    return business
