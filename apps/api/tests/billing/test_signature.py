"""The signature check, against the example of the Standard Webhooks libraries:
an implementation of our own would pass a test that only signs with itself."""

import base64
import hashlib
import hmac
from datetime import UTC, datetime, timedelta

import pytest

from askit_api.billing.signature import is_valid_signature, signing_keys

SECRET = "whsec_MfKQ9r8GKYqrTwjUPD8ILPZIo2LaLaSw"
WEBHOOK_ID = "msg_p5jXN8AQM9LWM0D4loKWxJek"
TIMESTAMP = "1614265330"
BODY = b'{"test": 2432232314}'
SIGNATURE = "v1,g0hM9SsE+OTPJTGt/tmIKtSyZlE3uFJELVlNIOLJ1OE="
SENT_AT = datetime.fromtimestamp(int(TIMESTAMP), UTC)


def check(
    *,
    webhook_id: str = WEBHOOK_ID,
    timestamp: str = TIMESTAMP,
    signatures: str = SIGNATURE,
    body: bytes = BODY,
    now: datetime = SENT_AT,
) -> bool:
    return is_valid_signature(
        keys=signing_keys(SECRET),
        webhook_id=webhook_id,
        timestamp=timestamp,
        signatures=signatures,
        body=body,
        now=now,
    )


def test_accepts_the_standard_webhooks_example() -> None:
    assert check()


def test_accepts_the_right_signature_among_several_while_a_secret_rotates() -> None:
    assert check(signatures=f"v1,c29tZXRoaW5nIGVsc2U= {SIGNATURE}")


@pytest.mark.parametrize(
    ("case", "webhook_id", "timestamp", "signatures", "body"),
    [
        ("another body", WEBHOOK_ID, TIMESTAMP, SIGNATURE, b'{"test": 2432232315}'),
        ("another id", "msg_other", TIMESTAMP, SIGNATURE, BODY),
        ("another timestamp", WEBHOOK_ID, "1614265331", SIGNATURE, BODY),
        ("no signature", WEBHOOK_ID, TIMESTAMP, "", BODY),
        ("an unknown version", WEBHOOK_ID, TIMESTAMP, SIGNATURE.replace("v1,", "v2,"), BODY),
        ("a timestamp that isn't a whole number", WEBHOOK_ID, "1614265330.0", SIGNATURE, BODY),
        # The same number in Arabic-Indic digits, which int() would read.
        (
            "a timestamp in other digits",
            WEBHOOK_ID,
            "١٦١٤٢٦٥٣٣٠",
            SIGNATURE,
            BODY,
        ),
    ],
)
def test_refuses_a_delivery_that_isnt_the_signed_one(
    case: str, webhook_id: str, timestamp: str, signatures: str, body: bytes
) -> None:
    assert not check(webhook_id=webhook_id, timestamp=timestamp, signatures=signatures, body=body)


@pytest.mark.parametrize(
    "offset", [timedelta(minutes=-5, seconds=-1), timedelta(minutes=5, seconds=1)]
)
def test_refuses_a_delivery_sent_more_than_five_minutes_from_now(offset: timedelta) -> None:
    assert not check(now=SENT_AT + offset)


@pytest.mark.parametrize("offset", [timedelta(minutes=-5), timedelta(minutes=5)])
def test_accepts_a_delivery_within_five_minutes(offset: timedelta) -> None:
    assert check(now=SENT_AT + offset)


def test_accepts_polars_first_scheme_keyed_by_the_secrets_own_bytes() -> None:
    # How `polar webhook listen` signs (seen on 2026-11-24).
    legacy = hmac.new(SECRET.encode(), f"{WEBHOOK_ID}.{TIMESTAMP}.".encode() + BODY, hashlib.sha256)

    assert check(signatures="v1," + base64.b64encode(legacy.digest()).decode())


def test_reads_a_secret_with_or_without_its_prefix() -> None:
    assert signing_keys(SECRET)[0] == signing_keys(SECRET.removeprefix("whsec_"))[0]


def test_a_secret_that_isnt_base64_has_only_its_own_bytes_as_key() -> None:
    assert signing_keys("whsec_not-base64-but-long!") == (b"whsec_not-base64-but-long!",)


def test_refuses_a_secret_too_short_to_be_safe() -> None:
    with pytest.raises(ValueError):
        signing_keys("whsec_c2hvcnQ=")
