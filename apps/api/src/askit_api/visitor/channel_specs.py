"""What sets each customer channel apart on the visitors' path (plan, 8.3b and
8.3d). The path and its order are the same for every channel (ADR 0008); a
spec is built for each request, with the business as the visitor named it."""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses.models import Business
from askit_api.businesses.service import BusinessService
from askit_api.channels import repository as channels_repository
from askit_api.conversations.constants import LINK_CHANNEL, WIDGET_CHANNEL, ConversationChannel
from askit_api.core.errors import AppError
from askit_api.visitor.constants import UNKNOWN_LINK_SCOPE, UNKNOWN_WIDGET_SCOPE
from askit_api.visitor.exceptions import (
    ChatNotAvailableError,
    EmbedTokenExpiredError,
    LinkNotFoundError,
    SiteNotAllowedError,
    WidgetNotFoundError,
)


@dataclass(frozen=True)
class ChannelSpec:
    # Where the channel's chats are stored; it also names its log lines.
    channel: ConversationChannel
    # The business as the visitor named it: the link's address or the
    # widget's key.
    public_id: str
    # The spam guard's scope for questions to a business that doesn't exist:
    # they all count together.
    unknown_scope: str
    # The business by `public_id`, whether it answers or not.
    find: Callable[[BusinessService, str], Awaitable[Business | None]]
    # Raises unless the owner has the channel open: ChatNotAvailableError, or
    # a reason of the channel's own.
    check_open: Callable[[AsyncSession, UUID], Awaitable[None]]
    # Raised when no business goes by `public_id`.
    not_found: Callable[[], AppError]


@dataclass(frozen=True)
class WidgetSite:
    """The site that hosts a widget's window, as an origin; None when the
    window's embed token couldn't vouch for one."""

    origin: str | None


def link_spec(slug: str) -> ChannelSpec:
    """The public link at askit.site/c/<slug> (plan, 8.2)."""
    return ChannelSpec(
        channel=LINK_CHANNEL,
        public_id=slug,
        unknown_scope=UNKNOWN_LINK_SCOPE,
        find=BusinessService.find_by_link,
        check_open=_check_link_open,
        not_found=LinkNotFoundError,
    )


def widget_spec(public_key: str, site: WidgetSite | None = None) -> ChannelSpec:
    """The widget, by its snippet's key (plan, 8.3d). It answers while it's on
    and has sites. With `site`, also only while that site is on its list,
    checked on every request, so removing a site stops the windows already
    open on it."""

    async def check_open(session: AsyncSession, business_id: UUID) -> None:
        await _check_widget_open(session, business_id, site)

    return ChannelSpec(
        channel=WIDGET_CHANNEL,
        public_id=public_key,
        unknown_scope=UNKNOWN_WIDGET_SCOPE,
        find=BusinessService.find_by_widget_key,
        check_open=check_open,
        not_found=WidgetNotFoundError,
    )


async def _check_link_open(session: AsyncSession, business_id: UUID) -> None:
    if not await channels_repository.is_link_enabled(session, business_id):
        raise ChatNotAvailableError()


async def _check_widget_open(
    session: AsyncSession, business_id: UUID, site: WidgetSite | None
) -> None:
    settings = await channels_repository.find_settings(session, business_id)
    # No sites, no widget (plan, 8.3).
    if settings is None or not settings.widget_enabled or not settings.allowed_origins:
        raise ChatNotAvailableError()
    if site is None:
        return
    if site.origin is None:
        raise EmbedTokenExpiredError()
    if site.origin not in settings.allowed_origins:
        raise SiteNotAllowedError()
