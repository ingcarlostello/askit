"""The dashboard's Widget & link section (plan, 8.3; design 2f): the snippet's
key, the public link's address and switch, and the widget's settings."""

import logging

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
from askit_api.widget.exceptions import (
    BusinessNameRequiredError,
    DemoBusinessError,
    InvalidOriginError,
    LinkAddressRequiredError,
)
from askit_api.widget.helpers import allowed_origin
from askit_api.widget.schemas import (
    LinkSettingsIn,
    LinkSettingsOut,
    WidgetAndLinkOut,
    WidgetSettingsIn,
    WidgetSettingsOut,
)

logger = logging.getLogger(__name__)

WIDGET_POSITION: TypeAdapter[WidgetPosition] = TypeAdapter(WidgetPosition)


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
            has_name=name is not None,
            is_demo=business.demo_slug is not None,
            link=LinkSettingsOut(
                address=business.public_slug,
                enabled=settings is not None and settings.link_enabled,
            ),
            widget=_widget_out(settings),
        )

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
