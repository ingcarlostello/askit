import pytest

from askit_api.conversations.helpers import refusal_kind
from askit_api.conversations.schemas import RefusalKind


@pytest.mark.parametrize(
    ("reason", "kind"),
    [
        (None, None),
        ("OFF_TOPIC", "off_topic"),
        ("BELOW_THRESHOLD", "off_topic"),
        ("NOT_ANSWERABLE", "not_documented"),
        ("NO_PASSAGES", "not_documented"),
        ("INVALID_OUTPUT", "not_documented"),
        ("NO_CITATION", "not_documented"),
        ("INVENTED_CITATION", "not_documented"),
    ],
)
def test_what_kind_of_refusal_each_reason_is(reason: str | None, kind: RefusalKind | None) -> None:
    assert refusal_kind(reason) == kind
