"""The visitor token (plan, 8.2; ADR 0008) and the widget's embed token (8.3d;
ADR 0009): the API signs them, and only a token the API signed, of its own
kind and still valid, reads back."""

from datetime import UTC, datetime, timedelta

import pytest

from askit_api.visitor.tokens import (
    read_embed_token,
    read_visitor_token,
    sign_embed_token,
    sign_visitor_token,
)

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


KEY = "pk_0123456789abcdef0123"
SITE = "https://laterraza.co"


def test_an_embed_token_reads_back_its_key_and_site() -> None:
    token = sign_embed_token(KEY, SITE, ISSUED, SECRET)

    read = read_embed_token(token.value, SECRET, ISSUED + timedelta(hours=1))

    assert read == token
    assert (read.public_key, read.site, read.expires_at) == (
        KEY,
        SITE,
        ISSUED + timedelta(hours=12),
    )


def test_an_embed_token_lasts_twelve_hours() -> None:
    token = sign_embed_token(KEY, "http://127.0.0.1:5500", ISSUED, SECRET)

    last_second = read_embed_token(token.value, SECRET, ISSUED + timedelta(hours=12, seconds=-1))
    expired = read_embed_token(token.value, SECRET, ISSUED + timedelta(hours=12))

    assert (last_second is not None, expired) == (True, None)


def test_an_embed_token_for_another_site_or_key_reads_as_none() -> None:
    version, key, site, issued, signature = sign_embed_token(KEY, SITE, ISSUED, SECRET).value.split(
        "."
    )
    other = sign_embed_token("pk_ffffffffffffffffffff", "https://otro.co", ISSUED, SECRET)
    _, other_key, other_site, _, _ = other.value.split(".")

    forged = [
        ".".join([version, other_key, site, issued, signature]),
        ".".join([version, key, other_site, issued, signature]),
    ]

    assert [read_embed_token(value, SECRET, ISSUED) for value in forged] == [None, None]


def test_one_kind_of_token_is_never_read_as_the_other() -> None:
    visitor = sign_visitor_token("visitor-1", ISSUED, SECRET).value
    embed = sign_embed_token(KEY, SITE, ISSUED, SECRET).value

    assert read_embed_token(visitor, SECRET, ISSUED) is None
    assert read_visitor_token(embed, SECRET, ISSUED) is None


@pytest.mark.parametrize(
    "value",
    ["", "e1", f"e1.{KEY}.aHR0cHM6Ly9sYXRlcnJhemEuY28.123", f"e1.{KEY}.%%%.1763391600.sig"],
)
def test_anything_else_reads_as_no_embed_token(value: str) -> None:
    assert read_embed_token(value, SECRET, ISSUED) is None


def test_an_embed_token_signed_with_another_secret_reads_as_none() -> None:
    token = sign_embed_token(KEY, SITE, ISSUED, b"1" * 32)

    assert read_embed_token(token.value, SECRET, ISSUED) is None
