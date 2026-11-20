"""What sets each customer channel apart on the visitors' path (plan, 8.3b).
The path and its order are the same for every channel (ADR 0008)."""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses.models import Business
from askit_api.businesses.service import BusinessService
from askit_api.channels import repository as channels_repository
from askit_api.conversations.constants import LINK_CHANNEL, ConversationChannel
from askit_api.core.errors import AppError
from askit_api.visitor.constants import UNKNOWN_LINK_SCOPE
from askit_api.visitor.exceptions import LinkNotFoundError


@dataclass(frozen=True)
class ChannelSpec:
    # Where the channel's chats are stored; it also names its log lines.
    channel: ConversationChannel
    # The spam guard's scope for questions to a business that doesn't exist:
    # they all count together.
    unknown_scope: str
    # The business as the visitor named it (the link's address, the widget's
    # key), whether it answers or not.
    find: Callable[[BusinessService, str], Awaitable[Business | None]]
    # Whether the owner has the channel on.
    is_on: Callable[[AsyncSession, UUID], Awaitable[bool]]
    # Raised when no business goes by that address or key.
    not_found: Callable[[], AppError]


# The public link, named by its address: askit.site/c/<address> (plan, 8.2).
LINK_SPEC = ChannelSpec(
    channel=LINK_CHANNEL,
    unknown_scope=UNKNOWN_LINK_SCOPE,
    find=BusinessService.find_by_link,
    is_on=channels_repository.is_link_enabled,
    not_found=LinkNotFoundError,
)
