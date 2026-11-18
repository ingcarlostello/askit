"""The visitor token (plan, 8.2; ADR 0008): the API signs it, it lasts 24 hours,
and only a token the API signed reads back."""

from datetime import UTC, datetime, timedelta

import pytest

from askit_api.visitor.tokens import read_visitor_token, sign_visitor_token

SECRET = b"0" * 32
ISSUED = datetime(2026, 11, 17, 15, 0, tzinfo=UTC)


def test_reads_back_the_visitor_it_was_signed_for() -> None:
    token = sign_visitor_token("visitor-1", ISSUED, SECRET)

    read = read_visitor_token(token.value, SECRET, ISSUED + timedelta(hours=1))

    assert read == token
    assert (read.visitor_id, read.expires_at) == ("visitor-1", ISSUED + timedelta(hours=24))


def test_lasts_twenty_four_hours() -> None:
    token = sign_visitor_token("visitor-1", ISSUED, SECRET)

    last_second = read_visitor_token(token.value, SECRET, ISSUED + timedelta(hours=24, seconds=-1))
    expired = read_visitor_token(token.value, SECRET, ISSUED + timedelta(hours=24))

    assert (last_second is not None, expired) == (True, None)


def test_a_token_signed_with_another_secret_reads_as_none() -> None:
    token = sign_visitor_token("visitor-1", ISSUED, b"1" * 32)

    assert read_visitor_token(token.value, SECRET, ISSUED) is None


def test_a_token_with_another_visitor_in_it_reads_as_none() -> None:
    signed = sign_visitor_token("visitor-1", ISSUED, SECRET).value
    version, _, issued, signature = signed.split(".")

    forged = ".".join([version, "visitor-2", issued, signature])

    assert read_visitor_token(forged, SECRET, ISSUED) is None


@pytest.mark.parametrize(
    "value", ["", "v1", "v1.visitor-1.123", "v2.visitor-1.1763391600.sig", "v1.a.not-a-time.sig"]
)
def test_anything_else_reads_as_none(value: str) -> None:
    assert read_visitor_token(value, SECRET, ISSUED) is None
