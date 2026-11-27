import re
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Final
from uuid import UUID

from askit_api.conversations.constants import CURSOR_PATTERN, OFF_TOPIC_REASONS
from askit_api.conversations.schemas import RefusalKind

_EPOCH: Final = datetime(1970, 1, 1, tzinfo=UTC)
_MICROSECOND: Final = timedelta(microseconds=1)


@dataclass(frozen=True)
class ConversationCursor:
    """The last conversation of a page, in the list's order: by its last
    message's time, then by id. The next page starts right after it."""

    updated_at: datetime
    id: UUID


def refusal_kind(reason: str | None) -> RefusalKind | None:
    """Which refusal a stored reason is, as the owner sees it; None for an
    answer."""
    if reason is None:
        return None
    return "off_topic" if reason in OFF_TOPIC_REASONS else "not_documented"


def encode_cursor(cursor: ConversationCursor) -> str:
    # Whole microseconds, not a float, so the time comes back exactly.
    microseconds = (cursor.updated_at - _EPOCH) // _MICROSECOND
    return f"{microseconds}_{cursor.id}"


def decode_cursor(value: str) -> ConversationCursor:
    """The cursor `encode_cursor` wrote. Raises ValueError for anything else."""
    if re.fullmatch(CURSOR_PATTERN, value) is None:
        raise ValueError("not a conversations cursor")
    microseconds, conversation_id = value.split("_")
    return ConversationCursor(
        updated_at=_EPOCH + int(microseconds) * _MICROSECOND, id=UUID(conversation_id)
    )
