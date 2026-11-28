from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import get_args
from uuid import UUID

import pytest

from askit_api.conversations.schemas import RefusalKind, UncoveredNoteOut
from askit_api.uncovered.constants import GroupStatus, OwnerAction
from askit_api.uncovered.helpers import (
    GroupFields,
    GroupState,
    after_answered,
    after_faq,
    after_joining,
    after_owner_action,
    faq_text,
    faq_title,
    is_asked_again,
    is_period_start,
)

NOW = datetime(2026, 11, 27, 15, 0, tzinfo=UTC)
MICROSECOND = timedelta(microseconds=1)
FAQ_ID = UUID("00000000-0000-4000-8000-000000000001")
OPEN = GroupFields(
    status="open", owner_kind=None, resolved_by=None, faq_document_id=None, hits_since_resolved=0
)
# Asked again after its FAQ: open, and still pointing at it.
ASKED_AGAIN = replace(OPEN, resolved_by="faq", faq_document_id=FAQ_ID)
RESOLVED = replace(
    OPEN, status="resolved", resolved_by="faq", faq_document_id=FAQ_ID, hits_since_resolved=3
)
DISMISSED = replace(OPEN, status="dismissed")
UNRESOLVED = OPEN
COVERED = replace(OPEN, status="resolved", resolved_by="covered")


@pytest.mark.parametrize(
    ("status", "detected", "joining", "after"),
    [
        pytest.param("open", "off_topic", "off_topic", ("open", "off_topic"), id="stays"),
        pytest.param(
            "open", "off_topic", "not_documented", ("open", "not_documented"), id="moves-list"
        ),
        pytest.param(
            "open", "not_documented", "off_topic", ("open", "not_documented"), id="keeps-list"
        ),
        pytest.param(
            "resolved", "not_documented", "not_documented", ("open", "not_documented"), id="reopens"
        ),
        pytest.param(
            "dismissed",
            "off_topic",
            "not_documented",
            ("dismissed", "not_documented"),
            id="stays-dismissed",
        ),
    ],
)
def test_a_group_once_a_refusal_joins_it(
    status: GroupStatus,
    detected: RefusalKind,
    joining: RefusalKind,
    after: tuple[GroupStatus, RefusalKind],
) -> None:
    joined = after_joining(GroupState(status=status, detected_kind=detected), joining)

    assert (joined.status, joined.detected_kind) == after


@pytest.mark.parametrize(
    ("status", "resolved_by", "expected"),
    [
        pytest.param("open", None, False, id="never-resolved"),
        pytest.param("open", "faq", True, id="reopened-after-its-faq"),
        pytest.param("open", "answer", True, id="reopened-after-an-answer"),
        pytest.param("resolved", "covered", False, id="resolved"),
        pytest.param("dismissed", "faq", False, id="dismissed"),
    ],
)
def test_a_group_is_asked_again_once_open_after_being_resolved(
    status: str, resolved_by: str | None, expected: bool
) -> None:
    assert is_asked_again(status, resolved_by) is expected


@pytest.mark.parametrize(
    ("since", "expected"),
    [
        pytest.param(NOW - timedelta(days=91), True, id="the-furthest-start"),
        pytest.param(NOW - timedelta(days=91) - MICROSECOND, False, id="just-too-far"),
        pytest.param(NOW, True, id="now"),
        pytest.param(NOW + MICROSECOND, False, id="after-now"),
    ],
)
def test_a_period_starts_at_most_91_days_back_and_never_after_now(
    since: datetime, expected: bool
) -> None:
    assert is_period_start(since, NOW) is expected


@pytest.mark.parametrize(
    ("group", "action", "after"),
    [
        pytest.param(OPEN, "dismiss", DISMISSED, id="dismisses"),
        pytest.param(DISMISSED, "dismiss", DISMISSED, id="dismissed-twice"),
        pytest.param(RESOLVED, "dismiss", None, id="no-dismissing-a-resolved-group"),
        pytest.param(
            replace(DISMISSED, resolved_by="covered"), "restore", UNRESOLVED, id="restores"
        ),
        pytest.param(OPEN, "restore", OPEN, id="restored-twice"),
        pytest.param(RESOLVED, "restore", None, id="no-restoring-a-resolved-group"),
        pytest.param(RESOLVED, "reopen", UNRESOLVED, id="reopens-and-forgets-its-faq"),
        pytest.param(ASKED_AGAIN, "reopen", ASKED_AGAIN, id="already-open"),
        pytest.param(DISMISSED, "reopen", None, id="no-reopening-a-dismissed-group"),
        pytest.param(OPEN, "cover", COVERED, id="covers"),
        pytest.param(ASKED_AGAIN, "cover", COVERED, id="covers-and-forgets-its-faq"),
        pytest.param(RESOLVED, "cover", RESOLVED, id="already-resolved"),
        pytest.param(DISMISSED, "cover", None, id="no-covering-a-dismissed-group"),
    ],
)
def test_a_group_once_the_owner_acts_on_it(
    group: GroupFields, action: OwnerAction, after: GroupFields | None
) -> None:
    assert after_owner_action(group, action) == after


@pytest.mark.parametrize(
    ("group", "kind", "after"),
    [
        pytest.param(OPEN, "off_topic", replace(OPEN, owner_kind="off_topic"), id="moves"),
        pytest.param(OPEN, None, None, id="needs-a-list"),
        pytest.param(RESOLVED, "off_topic", None, id="only-an-open-group"),
    ],
)
def test_the_owner_moves_an_open_group_to_a_list(
    group: GroupFields, kind: RefusalKind | None, after: GroupFields | None
) -> None:
    assert after_owner_action(group, "move", kind) == after


def test_answer_it_resolves_the_group_with_its_faq_and_counts_hits_again() -> None:
    other_faq = UUID("00000000-0000-4000-8000-000000000002")

    assert after_faq(ASKED_AGAIN, other_faq) == replace(
        OPEN, status="resolved", resolved_by="faq", faq_document_id=other_faq
    )


@pytest.mark.parametrize(
    ("group", "after"),
    [
        pytest.param(
            ASKED_AGAIN, replace(OPEN, status="resolved", resolved_by="answer"), id="resolves"
        ),
        pytest.param(RESOLVED, replace(RESOLVED, hits_since_resolved=4), id="adds-a-hit"),
        pytest.param(DISMISSED, None, id="leaves-a-dismissed-group"),
    ],
)
def test_a_later_answer_with_a_source(group: GroupFields, after: GroupFields | None) -> None:
    assert after_answered(group) == after


def test_an_faq_is_named_by_its_question_cut_to_fit_a_title() -> None:
    long_question = "¿" + "a" * 150 + "?"

    assert faq_title("¿Tienen parqueadero?") == "FAQ · ¿Tienen parqueadero?"
    assert len(faq_title(long_question)) == 120
    assert faq_title(long_question).endswith("a…")


def test_conversations_note_knows_every_group_status() -> None:
    # Written out in the conversations package, which this one depends on.
    note_status = UncoveredNoteOut.model_fields["status"].annotation

    assert get_args(note_status) == get_args(GroupStatus.__value__)


def test_an_faq_keeps_its_question_as_the_heading_of_its_answer() -> None:
    assert faq_text("¿Tienen parqueadero?", "No, pero hay uno público.") == (
        "# ¿Tienen parqueadero?\n\nNo, pero hay uno público.\n"
    )
