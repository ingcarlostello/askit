from datetime import datetime
from typing import Annotated, Any, Final

from fastapi import Depends

from askit_api.billing.exceptions import AccountDeletedError, SubscriptionPendingError
from askit_api.billing.router import get_billing_service
from askit_api.billing.service import BillingService
from askit_api.businesses.exceptions import DashboardNotAvailableError
from askit_api.core.auth import AuthenticatedUser, get_current_user
from askit_api.core.errors import ErrorResponse
from askit_api.limits.dependencies import get_now

# Any: FastAPI's `responses` mapping is untyped. What every Account endpoint
# can answer before its own work, for its OpenAPI.
ACCOUNT_ERRORS: Final[dict[int | str, dict[str, Any]]] = {
    401: {"model": ErrorResponse, "description": "Missing or invalid session token"},
    403: {
        "model": ErrorResponse,
        "description": "ACCOUNT_DELETED, DASHBOARD_NOT_AVAILABLE, SUBSCRIPTION_PENDING",
    },
}

CurrentUser = Annotated[AuthenticatedUser, Depends(get_current_user)]
Billing = Annotated[BillingService, Depends(get_billing_service)]
Now = Annotated[datetime, Depends(get_now)]


async def get_account_owner(user: CurrentUser, billing: Billing, now: Now) -> AuthenticatedUser:
    """Dependency for Account's endpoints (plan, 8.7): the signed-in user, if
    the account has or had the dashboard. That's comp, or a subscription that
    gives access or ended while its data is kept, so a lapsed account can
    still export and delete. A payment on its way waits for it; any other
    account gets the demo's answer, and a deleted one ACCOUNT_DELETED, before
    anything is read or written."""
    if await billing.is_deleted(user.user_id):
        raise AccountDeletedError()
    await _check_access(user, billing, now)
    return user


async def get_leaving_owner(user: CurrentUser, billing: Billing, now: Now) -> AuthenticatedUser:
    """Dependency for deleting the account (plan, 8.7e1): the same accounts as
    Account's, and one already deleted whose session outlived it, so a retry
    finishes a deletion that stopped halfway (8.7e2's last step is Clerk's)."""
    if await billing.is_deleted(user.user_id):
        return user
    await _check_access(user, billing, now)
    return user


async def _check_access(user: AuthenticatedUser, billing: BillingService, now: datetime) -> None:
    access = await billing.access_for(user.user_id, now)
    if access.state == "pending":
        raise SubscriptionPendingError()
    if access.state == "none":
        raise DashboardNotAvailableError()
