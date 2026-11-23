from datetime import datetime
from typing import Annotated, Any, Final

from fastapi import APIRouter, Depends, Path, Query, Request, Response, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant.service import AssistantService
from askit_api.businesses.constants import PUBLIC_KEY_PATTERN
from askit_api.businesses.dependencies import DASHBOARD_ERRORS, get_current_business
from askit_api.businesses.models import Business
from askit_api.core.config import Settings, get_settings
from askit_api.core.db import get_session
from askit_api.core.errors import INVALID_REQUEST, ErrorResponse
from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.core.security import get_client_ip, require_internal_caller
from askit_api.limits.dependencies import get_now
from askit_api.widget.constants import (
    LOGO_CACHE_AT_VERSION,
    LOGO_CACHE_OTHERWISE,
    LOGO_CONTENT_TYPES,
    LOGO_MAX_BYTES,
    LOGO_VERSION_LENGTH,
)
from askit_api.widget.schemas import LinkSettingsIn, WidgetAndLinkOut, WidgetSettingsIn
from askit_api.widget.service import LogosService, LogoUpload, WidgetService

router = APIRouter(prefix="/widget", tags=["widget"])
# Only askit.site's server calls it, with the internal secret and the
# visitor's IP (ADR 0008); it serves the logo at askit.site/logos/… (8.3f).
logos_router = APIRouter(
    prefix="/logos", tags=["widget"], dependencies=[Depends(require_internal_caller)]
)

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
_LOGO_UPLOAD_ERRORS: Final[dict[int | str, dict[str, Any]]] = {
    409: {"model": ErrorResponse, "description": "DEMO_BUSINESS, BUSINESS_NAME_REQUIRED"},
    413: {"model": ErrorResponse, "description": "Request larger than any valid upload"},
    422: {
        "model": ErrorResponse,
        "description": (
            "VALIDATION_ERROR, UNSUPPORTED_LOGO_FORMAT, LOGO_TOO_LARGE or LOGO_UNREADABLE"
        ),
    },
}
_LOGO_RESPONSES: Final[dict[int | str, dict[str, Any]]] = {
    200: {
        "content": {content_type: {} for content_type in LOGO_CONTENT_TYPES.values()},
        "description": "The logo",
    },
    401: {"model": ErrorResponse, "description": "Missing internal secret"},
    404: {"model": ErrorResponse, "description": "LOGO_NOT_FOUND"},
    429: {"model": ErrorResponse, "description": "RATE_LIMITED"},
    **INVALID_REQUEST,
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


def get_logo_rate_limiter(request: Request) -> SlidingWindowRateLimiter:
    limiter: SlidingWindowRateLimiter = request.app.state.logo_rate_limiter
    return limiter


def get_logos_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    rate_limiter: Annotated[SlidingWindowRateLimiter, Depends(get_logo_rate_limiter)],
) -> LogosService:
    return LogosService(session, rate_limiter)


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


@router.put("/logo", responses=DASHBOARD_ERRORS | _LOGO_UPLOAD_ERRORS)
async def save_logo(
    file: UploadFile, business: CurrentBusiness, service: Service
) -> WidgetAndLinkOut:
    """The logo of the widget and the link: a PNG, JPEG or WebP up to 256 KB,
    by its extension and its real content. A JPEG is kept without its metadata
    (location, camera, comments), and nothing is re-encoded. Refused for a demo
    business, and before the business has a name."""
    # One byte past the limit is enough to know it's too large.
    upload = LogoUpload(file_name=file.filename, data=await file.read(LOGO_MAX_BYTES + 1))
    return await service.save_logo(business, upload)


@router.delete("/logo", responses=DASHBOARD_ERRORS)
async def delete_logo(business: CurrentBusiness, service: Service) -> WidgetAndLinkOut:
    """Removes the logo, if there is one: the business's initials show instead."""
    return await service.delete_logo(business)


@logos_router.get("/{public_key}", response_class=Response, responses=_LOGO_RESPONSES)
async def get_logo(
    public_key: Annotated[str, Path(pattern=PUBLIC_KEY_PATTERN)],
    service: Annotated[LogosService, Depends(get_logos_service)],
    client_ip: Annotated[str | None, Depends(get_client_ip)],
    now: Annotated[datetime, Depends(get_now)],
    v: Annotated[str | None, Query(max_length=LOGO_VERSION_LENGTH)] = None,
) -> Response:
    """A business's logo, by the key in its widget's snippet, at 120 a minute
    per visitor IP. At its current version (`v`, from GET /widget) it may be
    cached for good; at any other, it's the current logo, checked again on
    every use."""
    logo = await service.logo(public_key, client_ip, now)
    cache = LOGO_CACHE_AT_VERSION if v == logo.digest else LOGO_CACHE_OTHERWISE
    return Response(logo.image, media_type=logo.content_type, headers={"Cache-Control": cache})
