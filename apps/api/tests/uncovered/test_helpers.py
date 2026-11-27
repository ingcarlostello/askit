from datetime import UTC, datetime, timedelta

import pytest

from askit_api.conversations.schemas import RefusalKind
from askit_api.uncovered.constants import GroupStatus
from askit_api.uncovered.helpers import GroupState, after_joining, is_asked_again, is_period_start

NOW = datetime(2026, 11, 27, 15, 0, tzinfo=UTC)
MICROSECOND = timedelta(microseconds=1)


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
