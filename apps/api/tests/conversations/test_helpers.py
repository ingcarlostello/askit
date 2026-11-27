from datetime import UTC, datetime, timedelta, timezone
from uuid import UUID

import pytest

from askit_api.conversations.helpers import (
    ConversationCursor,
    decode_cursor,
    encode_cursor,
    refusal_kind,
)
from askit_api.conversations.schemas import RefusalKind

CONVERSATION_ID = UUID("3f2a6c1e-8b7d-4e5f-9a0b-1c2d3e4f5a6b")
FULL_WIDTH_DIGITS = "".join(chr(0xFF10 + int(digit)) for digit in "1764")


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


def test_a_cursor_brings_back_the_exact_microsecond() -> None:
    cursor = ConversationCursor(
        updated_at=datetime(2026, 11, 26, 15, 4, 5, 123457, tzinfo=UTC), id=CONVERSATION_ID
    )

    encoded = encode_cursor(cursor)

    assert encoded == f"1795705445123457_{CONVERSATION_ID}"
    assert decode_cursor(encoded) == cursor


def test_a_cursor_is_the_same_instant_in_any_time_zone() -> None:
    bogota = timezone(timedelta(hours=-5))
    in_bogota = datetime(2026, 11, 26, 10, 4, 5, tzinfo=bogota)

    encoded = encode_cursor(ConversationCursor(updated_at=in_bogota, id=CONVERSATION_ID))

    assert decode_cursor(encoded).updated_at == in_bogota


@pytest.mark.parametrize(
    "value",
    [
        "",
        "abc",
        f"_{CONVERSATION_ID}",
        f"1764169445123457-{CONVERSATION_ID}",
        f"1764169445123457_{str(CONVERSATION_ID).upper()}",
        f"123456789012345678_{CONVERSATION_ID}",
        "1764169445123457_not-a-uuid",
        # Full-width digits, which a Unicode \d would have taken.
        f"{FULL_WIDTH_DIGITS}_{CONVERSATION_ID}",
    ],
)
def test_anything_else_is_not_a_cursor(value: str) -> None:
    with pytest.raises(ValueError, match="not a conversations cursor"):
        decode_cursor(value)
