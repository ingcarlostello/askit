"""The uncovered questions' rules, as pure functions (rules, 9)."""

from dataclasses import dataclass
from datetime import datetime

from askit_api.conversations.schemas import RefusalKind
from askit_api.uncovered.constants import PERIOD_MAX, GroupStatus


@dataclass(frozen=True)
class GroupState:
    status: GroupStatus
    detected_kind: RefusalKind


def after_joining(group: GroupState, kind: RefusalKind) -> GroupState:
    """A group once a new refusal joins it (plan, 8.5): a resolved group reopens
    and a dismissed one stays dismissed; one not documented question puts the
    group under "Not in your documents"."""
    return GroupState(
        status="open" if group.status == "resolved" else group.status,
        detected_kind="not_documented" if kind == "not_documented" else group.detected_kind,
    )


def is_asked_again(status: str, resolved_by: str | None) -> bool:
    """An open group that was resolved once: only a refusal reopens one and
    keeps how it was resolved (plan, 8.5b)."""
    return status == "open" and resolved_by is not None


def is_period_start(since: datetime, now: datetime) -> bool:
    """Whether the owner's list may count from `since` (plan, 8.5b1): not after
    now, and at most PERIOD_MAX before it."""
    return now - PERIOD_MAX <= since <= now
