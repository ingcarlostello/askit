from typing import Annotated, Any, Final

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant.service import AssistantService
from askit_api.businesses.dependencies import DASHBOARD_ERRORS, get_current_business
from askit_api.businesses.models import Business
from askit_api.core.config import Settings, get_settings
from askit_api.core.db import get_session
from askit_api.core.errors import ErrorResponse
from askit_api.widget.schemas import LinkSettingsIn, WidgetAndLinkOut, WidgetSettingsIn
from askit_api.widget.service import WidgetService

router = APIRouter(prefix="/widget", tags=["widget"])

# Any: FastAPI's `responses` mapping is untyped.
_SETTINGS_ERRORS: Final[dict[int | str, dict[str, Any]]] = {
    409: {"model": ErrorResponse, "description": "DEMO_BUSINESS, BUSINESS_NAME_REQUIRED"},
    422: {"model": ErrorResponse, "description": "VALIDATION_ERROR, INVALID_ORIGIN"},
}
_LINK_ERRORS: Final[dict[int | str, dict[str, Any]]] = {
    409: {
        "model": ErrorResponse,
        "description": "DEMO_BUSINESS, BUSINESS_NAME_REQUIRED, LINK_ADDRESS_ALREADY_SET,"
        " LINK_ADDRESS_TAKEN, LINK_ADDRESS_REQUIRED",
    },
    422: {"model": ErrorResponse, "description": "VALIDATION_ERROR, INVALID_LINK_ADDRESS"},
}


def get_widget_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> WidgetService:
    return WidgetService(
        session,
        assistant=AssistantService(session),
        allow_local_origins=settings.widget_local_origins,
    )


CurrentBusiness = Annotated[Business, Depends(get_current_business)]
Service = Annotated[WidgetService, Depends(get_widget_service)]


@router.get("", responses=DASHBOARD_ERRORS)
async def get_widget(business: CurrentBusiness, service: Service) -> WidgetAndLinkOut:
    """The Widget & link section (design 2f): the snippet's key, the public link
    and the widget's settings, with their defaults until the first save."""
    return await service.get(business)


@router.put("/settings", responses=DASHBOARD_ERRORS | _SETTINGS_ERRORS)
async def save_widget_settings(
    body: WidgetSettingsIn, business: CurrentBusiness, service: Service
) -> WidgetAndLinkOut:
    """Saves the widget's settings at once. Each allowed site, a domain or an
    address, is kept as its origin (https://<host>), once; one that isn't
    plainly a website gets INVALID_ORIGIN with its index. Refused for a demo
    business, and before the business has a name."""
    return await service.save_widget(business, body)


@router.put("/link", responses=DASHBOARD_ERRORS | _LINK_ERRORS)
async def change_link(
    body: LinkSettingsIn, business: CurrentBusiness, service: Service
) -> WidgetAndLinkOut:
    """Sets the link's address and turns the link on or off. The address is
    set once: its own address again changes nothing, and another one gets
    LINK_ADDRESS_ALREADY_SET, since only support changes it. Refused for a
    demo business, and before the business has a name."""
    return await service.change_link(business, body)
