from typing import Annotated

from fastapi import APIRouter, Depends

from askit_api.account.dependencies import ACCOUNT_ERRORS, get_account_owner
from askit_api.account.schemas import AccountOut, PreferencesIn
from askit_api.account.service import AccountService
from askit_api.billing.router import get_billing_service
from askit_api.billing.service import BillingService
from askit_api.core.auth import AuthenticatedUser
from askit_api.core.errors import INVALID_REQUEST

router = APIRouter(prefix="/account", tags=["account"])


def get_account_service(
    billing: Annotated[BillingService, Depends(get_billing_service)],
) -> AccountService:
    return AccountService(billing)


AccountOwner = Annotated[AuthenticatedUser, Depends(get_account_owner)]
Service = Annotated[AccountService, Depends(get_account_service)]


@router.get("", responses=ACCOUNT_ERRORS)
async def get_account(user: AccountOwner, service: Service) -> AccountOut:
    """The signed-in account's own settings (design 2j): its language, its
    time zone and the dashboard's look. For any account that has or had the
    dashboard, a limited one included. Reading them writes nothing."""
    return await service.account(user.user_id)


@router.put("/preferences", responses=ACCOUNT_ERRORS | INVALID_REQUEST)
async def save_preferences(body: PreferencesIn, user: AccountOwner, service: Service) -> AccountOut:
    """Keeps Account's settings, sent whole on each change. From then on the
    dashboard and the emails use its language. An unknown time zone is a 422
    that names the field, never its value."""
    return await service.save_preferences(user.user_id, body)
