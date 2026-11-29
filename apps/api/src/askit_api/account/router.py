from datetime import datetime
from typing import Annotated, Any, Final

from fastapi import APIRouter, Depends, Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.account.dependencies import ACCOUNT_ERRORS, get_account_owner, get_leaving_owner
from askit_api.account.schemas import AccountOut, PreferencesIn
from askit_api.account.service import (
    AccountDeleter,
    AccountExporter,
    AccountService,
    ExportSources,
)
from askit_api.assistant.service import AssistantService
from askit_api.billing.polar import PaymentsProvider
from askit_api.billing.router import get_billing_service, get_payments
from askit_api.billing.service import BillingService
from askit_api.businesses.service import BusinessService
from askit_api.conversations.service import ConversationsService
from askit_api.core.auth import AuthenticatedUser
from askit_api.core.db import get_session
from askit_api.core.errors import INVALID_REQUEST, ErrorResponse
from askit_api.core.i18n import Locale
from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.documents.router import get_documents_service, get_file_storage
from askit_api.documents.service import DocumentsService
from askit_api.limits.dependencies import get_now
from askit_api.storage.base import FileStorage
from askit_api.uncovered.router import get_uncovered_service
from askit_api.uncovered.service import UncoveredService
from askit_api.widget.router import get_widget_service
from askit_api.widget.service import WidgetService

router = APIRouter(prefix="/account", tags=["account"])

# Any: FastAPI's `responses` mapping is untyped.
EXPORT_RESPONSES: Final[dict[int | str, dict[str, Any]]] = {
    200: {"content": {"application/zip": {}}, "description": "The account's data, one ZIP"},
    429: {"model": ErrorResponse, "description": "RATE_LIMITED"},
}
DELETE_RESPONSES: Final[dict[int | str, dict[str, Any]]] = {
    401: {"model": ErrorResponse, "description": "Missing or invalid session token"},
    403: {
        "model": ErrorResponse,
        "description": "REVERIFICATION_REQUIRED, DASHBOARD_NOT_AVAILABLE, SUBSCRIPTION_PENDING",
    },
    409: {"model": ErrorResponse, "description": "DEMO_BUSINESS_OWNER"},
}


def get_account_deleter(
    session: Annotated[AsyncSession, Depends(get_session)],
    storage: Annotated[FileStorage, Depends(get_file_storage)],
    payments: Annotated[PaymentsProvider | None, Depends(get_payments)],
) -> AccountDeleter:
    return AccountDeleter(session, storage, payments)


def get_account_service(
    billing: Annotated[BillingService, Depends(get_billing_service)],
) -> AccountService:
    return AccountService(billing)


def get_export_rate_limiter(request: Request) -> SlidingWindowRateLimiter:
    limiter: SlidingWindowRateLimiter = request.app.state.export_rate_limiter
    return limiter


def get_account_exporter(
    session: Annotated[AsyncSession, Depends(get_session)],
    billing: Annotated[BillingService, Depends(get_billing_service)],
    documents: Annotated[DocumentsService, Depends(get_documents_service)],
    widget: Annotated[WidgetService, Depends(get_widget_service)],
    uncovered: Annotated[UncoveredService, Depends(get_uncovered_service)],
    rate_limiter: Annotated[SlidingWindowRateLimiter, Depends(get_export_rate_limiter)],
) -> AccountExporter:
    sources = ExportSources(
        session=session,
        billing=billing,
        businesses=BusinessService(session),
        assistant=AssistantService(session),
        widget=widget,
        documents=documents,
        conversations=ConversationsService(session),
        uncovered=uncovered,
    )
    return AccountExporter(sources, rate_limiter)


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


@router.get(
    "/export",
    response_class=Response,
    responses=EXPORT_RESPONSES | ACCOUNT_ERRORS | INVALID_REQUEST,
)
async def export_account_data(
    user: AccountOwner,
    locale: Annotated[Locale, Query()],
    exporter: Annotated[AccountExporter, Depends(get_account_exporter)],
    now: Annotated[datetime, Depends(get_now)],
) -> Response:
    """ "Download my data" (design 2j; Ley 1581): a ZIP with the account, its
    subscription and demo counts, and its business's settings, documents,
    originals, passages, conversations and uncovered questions, named and
    headed in `locale`. The browser asks it directly, like an upload. At most
    5 an hour per account (RATE_LIMITED, with the seconds to wait)."""
    export = await exporter.export(user.user_id, locale, now)
    return Response(
        export.data,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{export.file_name}"'},
    )


@router.delete("", status_code=204, response_class=Response, responses=DELETE_RESPONSES)
async def delete_account(
    user: Annotated[AuthenticatedUser, Depends(get_leaving_owner)],
    deleter: Annotated[AccountDeleter, Depends(get_account_deleter)],
    now: Annotated[datetime, Depends(get_now)],
) -> Response:
    """Deletes the account and everything of it (plan, 8.7e1; Ley 1581): its
    Polar customer, anonymized, which cancels its plan at once; its business's
    originals in R2 and every row; its account's rows, leaving a tombstone. It
    needs a first factor from the last 10 minutes (REVERIFICATION_REQUIRED).
    An account already deleted may call it again: a retry finishes a deletion
    that stopped halfway. The web deletes the Clerk user next."""
    await deleter.delete(user, now)
    return Response(status_code=204)
