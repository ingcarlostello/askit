"""The recorder's rules, as pure functions (rules, 9)."""

from dataclasses import dataclass

from askit_api.conversations.schemas import RefusalKind
from askit_api.uncovered.constants import GroupStatus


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
