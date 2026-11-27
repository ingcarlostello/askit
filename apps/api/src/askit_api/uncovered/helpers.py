"""The uncovered questions' rules, as pure functions (rules, 9)."""

from dataclasses import dataclass, replace
from datetime import datetime
from uuid import UUID

from askit_api.conversations.schemas import RefusalKind
from askit_api.documents.constants import PASTE_TITLE_MAX_LENGTH
from askit_api.uncovered.constants import (
    FAQ_TITLE_PREFIX,
    PERIOD_MAX,
    GroupStatus,
    OwnerAction,
    ResolvedBy,
)


@dataclass(frozen=True)
class GroupState:
    status: GroupStatus
    detected_kind: RefusalKind


@dataclass(frozen=True)
class GroupFields:
    """What the owner's actions, "Answer it" and later answers change in a
    group (plan, 8.5b2). The names are its columns'."""

    status: GroupStatus
    owner_kind: RefusalKind | None
    resolved_by: ResolvedBy | None
    faq_document_id: UUID | None
    hits_since_resolved: int


def after_joining(group: GroupState, kind: RefusalKind) -> GroupState:
    """A group once a new refusal joins it (plan, 8.5): a resolved group reopens
    and a dismissed one stays dismissed; one not documented question puts the
    group under "Not in your documents"."""
    return GroupState(
        status="open" if group.status == "resolved" else group.status,
        detected_kind="not_documented" if kind == "not_documented" else group.detected_kind,
    )


def after_owner_action(
    group: GroupFields, action: OwnerAction, kind: RefusalKind | None = None
) -> GroupFields | None:
    """The group once the owner acts on it, or None when the action no longer
    applies to its status. An action whose status the group already has
    changes nothing, so a repeated click is harmless. Restoring or reopening
    forgets how it was resolved: only a refusal leaves "asked again"."""
    match action:
        case "dismiss":
            if group.status == "open":
                return replace(group, status="dismissed")
            return group if group.status == "dismissed" else None
        case "restore":
            if group.status == "dismissed":
                return _unresolved(group)
            return group if group.status == "open" else None
        case "reopen":
            if group.status == "resolved":
                return _unresolved(group)
            return group if group.status == "open" else None
        case "cover":
            if group.status == "open":
                return _resolved(group, "covered")
            return group if group.status == "resolved" else None
        case "move":
            if group.status != "open" or kind is None:
                return None
            return replace(group, owner_kind=kind)


def after_faq(group: GroupFields, document_id: UUID) -> GroupFields:
    """The group resolved by the FAQ "Answer it" saved."""
    return _resolved(group, "faq", document_id)


def after_answered(group: GroupFields) -> GroupFields | None:
    """The group a later answer with a source is near (plan, 8.5b2): an open
    one is resolved by it, a resolved one gets a hit, and a dismissed one stays
    as it is (None)."""
    if group.status == "open":
        return _resolved(group, "answer")
    if group.status == "resolved":
        return replace(group, hits_since_resolved=group.hits_since_resolved + 1)
    return None


def _resolved(
    group: GroupFields, resolved_by: ResolvedBy, faq_document_id: UUID | None = None
) -> GroupFields:
    # Its hits count again from this resolution.
    return replace(
        group,
        status="resolved",
        resolved_by=resolved_by,
        faq_document_id=faq_document_id,
        hits_since_resolved=0,
    )


def _unresolved(group: GroupFields) -> GroupFields:
    return replace(
        group, status="open", resolved_by=None, faq_document_id=None, hits_since_resolved=0
    )


def faq_title(question: str) -> str:
    """The FAQ's name: "FAQ · " and the question, cut to fit a pasted text's
    title."""
    title = FAQ_TITLE_PREFIX + question
    if len(title) <= PASTE_TITLE_MAX_LENGTH:
        return title
    return title[: PASTE_TITLE_MAX_LENGTH - 1].rstrip() + "…"


def faq_text(question: str, answer: str) -> str:
    """The FAQ as Markdown: the whole question as its heading, so it stays in
    the passage that answers it (plan, 5.4)."""
    return f"# {question}\n\n{answer}\n"


def is_asked_again(status: str, resolved_by: str | None) -> bool:
    """An open group that was resolved once: only a refusal reopens one and
    keeps how it was resolved (plan, 8.5b)."""
    return status == "open" and resolved_by is not None


def is_period_start(since: datetime, now: datetime) -> bool:
    """Whether the owner's list may count from `since` (plan, 8.5b1): not after
    now, and at most PERIOD_MAX before it."""
    return now - PERIOD_MAX <= since <= now
