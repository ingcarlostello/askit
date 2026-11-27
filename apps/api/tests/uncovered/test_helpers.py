import pytest

from askit_api.conversations.schemas import RefusalKind
from askit_api.uncovered.constants import GroupStatus
from askit_api.uncovered.helpers import GroupState, after_joining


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
