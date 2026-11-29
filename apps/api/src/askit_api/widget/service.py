"""The dashboard's Widget & link section (plan, 8.3; design 2f): the snippet's
key, the public link's address and switch, the widget's settings and the
logo; and the logo for askit.site's server."""

import hashlib
import logging
import math
from dataclasses import dataclass
from datetime import datetime
from pathlib import PurePath

from pydantic import TypeAdapter
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant.service import AssistantService
from askit_api.businesses.models import Business
from askit_api.businesses.service import BusinessService
from askit_api.channels import repository as channels_repository
from askit_api.channels.constants import (
    DEFAULT_WIDGET_COLOR,
    DEFAULT_WIDGET_POSITION,
    WidgetPosition,
)
from askit_api.channels.models import ChannelSettings
from askit_api.core.db import bind_business
from askit_api.core.errors import RateLimitedError
from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.demo.constants import UNKNOWN_CLIENT
from askit_api.widget import repository as widget_repository
from askit_api.widget.constants import (
    LOGO_CONTENT_TYPES,
    LOGO_FORMAT_BY_EXTENSION,
    LOGO_MAX_BYTES,
)
from askit_api.widget.exceptions import (
    BusinessNameRequiredError,
    DemoBusinessError,
    InvalidOriginError,
    LinkAddressRequiredError,
    LogoNotFoundError,
    LogoTooLargeError,
    LogoUnreadableError,
    UnsupportedLogoFormatError,
)
from askit_api.widget.helpers import allowed_origin
from askit_api.widget.images import jpeg_without_metadata, logo_format
from askit_api.widget.models import WidgetLogo
from askit_api.widget.schemas import (
    LinkSettingsIn,
    LinkSettingsOut,
    WidgetAndLinkOut,
    WidgetSettingsIn,
    WidgetSettingsOut,
)

logger = logging.getLogger(__name__)

WIDGET_POSITION: TypeAdapter[WidgetPosition] = TypeAdapter(WidgetPosition)


@dataclass(frozen=True)
class LogoUpload:
    """A logo as received: the name the browser sent and, at most, one byte
    past the limit."""

    file_name: str | None
    data: bytes


@dataclass(frozen=True)
class _CheckedLogo:
    content_type: str
    image: bytes


class WidgetService:
    """The session must be bound to the business (ADR 0001)."""

    def __init__(
        self, session: AsyncSession, *, assistant: AssistantService, allow_local_origins: bool
    ) -> None:
        self._session = session
        self._assistant = assistant
        self._allow_local_origins = allow_local_origins

    async def get(self, business: Business) -> WidgetAndLinkOut:
        settings = await channels_repository.find_settings(self._session, business.id)
        name = await self._assistant.business_name(business.id)
        return WidgetAndLinkOut(
            public_key=business.public_key,
            logo_version=await widget_repository.find_logo_version(self._session, business.id),
            has_name=name is not None,
            is_demo=business.demo_slug is not None,
            link=LinkSettingsOut(
                address=business.public_slug,
                enabled=settings is not None and settings.link_enabled,
            ),
            widget=_widget_out(settings),
        )

    async def logo(self, business: Business) -> WidgetLogo | None:
        """The widget's logo as the owner uploaded it, for the account's export
        (plan, 8.7d)."""
        return await widget_repository.find_logo(self._session, business.id)

    async def save_widget(self, business: Business, changes: WidgetSettingsIn) -> WidgetAndLinkOut:
        """Raises DemoBusinessError, BusinessNameRequiredError and
        InvalidOriginError."""
        await self._check_can_publish(business)
        origins = self._origins(changes.allowed_origins)
        await channels_repository.save_settings(
            self._session,
            business.id,
            {
                "widget_enabled": changes.enabled,
                "widget_color": changes.color,
                "widget_position": changes.position,
                "allowed_origins": origins,
            },
        )
        await self._session.commit()
        # Ids and counts only (rules, 16).
        logger.info("widget_saved business_id=%s origins=%d", business.id, len(origins))
        return await self.get(business)

    async def change_link(self, business: Business, change: LinkSettingsIn) -> WidgetAndLinkOut:
        """The address first, then the switch, in one transaction: nothing
        changes unless everything does. Raises DemoBusinessError,
        BusinessNameRequiredError, the address's errors (BusinessService.
        set_link_address) and LinkAddressRequiredError."""
        await self._check_can_publish(business)
        if change.address is not None:
            await BusinessService(self._session).set_link_address(business, change.address)
        if change.enabled is not None:
            if change.enabled and business.public_slug is None:
                raise LinkAddressRequiredError()
            await channels_repository.save_settings(
                self._session, business.id, {"link_enabled": change.enabled}
            )
        await self._session.commit()
        logger.info("link_changed business_id=%s", business.id)
        return await self.get(business)

    async def save_logo(self, business: Business, upload: LogoUpload) -> WidgetAndLinkOut:
        """Creates or replaces the logo, a JPEG without its metadata. Raises
        DemoBusinessError, BusinessNameRequiredError, LogoTooLargeError,
        UnsupportedLogoFormatError and LogoUnreadableError."""
        await self._check_can_publish(business)
        logo = _checked_logo(upload)
        await widget_repository.save_logo(
            self._session,
            business.id,
            content_type=logo.content_type,
            image=logo.image,
            digest=hashlib.sha256(logo.image).hexdigest(),
        )
        await self._session.commit()
        logger.info("logo_saved business_id=%s size_bytes=%d", business.id, len(logo.image))
        return await self.get(business)

    async def delete_logo(self, business: Business) -> WidgetAndLinkOut:
        """Removes the logo, if any: the widget and the link show the initials."""
        await widget_repository.delete_logo(self._session, business.id)
        await self._session.commit()
        logger.info("logo_deleted business_id=%s", business.id)
        return await self.get(business)

    async def _check_can_publish(self, business: Business) -> None:
        if business.demo_slug is not None:
            raise DemoBusinessError()
        if await self._assistant.business_name(business.id) is None:
            raise BusinessNameRequiredError()

    def _origins(self, sites: list[str]) -> list[str]:
        """Each site as its origin, once, in the order typed."""
        origins: list[str] = []
        for index, site in enumerate(sites):
            origin = allowed_origin(site, allow_local=self._allow_local_origins)
            if origin is None:
                raise InvalidOriginError(index)
            origins.append(origin)
        return list(dict.fromkeys(origins))


class LogosService:
    """Logos for askit.site's server, which shows them on the link, the widget
    and the dashboard's preview. No session: anyone may see a business's logo
    by its key."""

    def __init__(self, session: AsyncSession, rate_limiter: SlidingWindowRateLimiter) -> None:
        self._session = session
        self._rate_limiter = rate_limiter

    async def logo(self, public_key: str, client_ip: str | None, now: datetime) -> WidgetLogo:
        """Raises RateLimitedError and LogoNotFoundError."""
        decision = self._rate_limiter.hit(client_ip or UNKNOWN_CLIENT, now)
        if not decision.is_allowed:
            raise RateLimitedError(math.ceil(decision.retry_after.total_seconds()))
        business = await BusinessService(self._session).find_by_widget_key(public_key)
        if business is None:
            raise LogoNotFoundError()
        await bind_business(self._session, business.id)
        logo = await widget_repository.find_logo(self._session, business.id)
        if logo is None:
            raise LogoNotFoundError()
        return logo


def _checked_logo(upload: LogoUpload) -> _CheckedLogo:
    """The logo to store: a PNG, JPEG or WebP by its extension and by its real
    content (rules, 16), within the limit, and a JPEG without its metadata."""
    if len(upload.data) > LOGO_MAX_BYTES:
        raise LogoTooLargeError(LOGO_MAX_BYTES)
    extension = PurePath(upload.file_name or "").suffix.lower()
    claimed = LOGO_FORMAT_BY_EXTENSION.get(extension)
    if claimed is None or logo_format(upload.data) != claimed:
        raise UnsupportedLogoFormatError()
    image = upload.data
    if claimed == "jpeg":
        stripped = jpeg_without_metadata(image)
        if stripped is None:
            raise LogoUnreadableError()
        image = stripped
    return _CheckedLogo(content_type=LOGO_CONTENT_TYPES[claimed], image=image)


def _widget_out(settings: ChannelSettings | None) -> WidgetSettingsOut:
    if settings is None:
        # The columns' defaults (migration 0011), until the first save.
        return WidgetSettingsOut(
            enabled=True,
            color=DEFAULT_WIDGET_COLOR,
            position=DEFAULT_WIDGET_POSITION,
            allowed_origins=[],
        )
    return WidgetSettingsOut(
        enabled=settings.widget_enabled,
        color=settings.widget_color,
        position=WIDGET_POSITION.validate_python(settings.widget_position),
        allowed_origins=settings.allowed_origins,
    )
