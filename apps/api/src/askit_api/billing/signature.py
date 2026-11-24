"""Polar's webhook signatures, checked by hand on the raw body (plan, 8.4a), in
the Standard Webhooks format (standardwebhooks.com): one or more "v1,<base64>"
HMAC-SHA256 of "<webhook-id>.<timestamp>.<body>"."""

import base64
import binascii
import hashlib
import hmac
from collections.abc import Sequence
from datetime import datetime
from typing import Final

from askit_api.billing.constants import SIGNATURE_TOLERANCE

SECRET_PREFIX: Final = "whsec_"
# Shorter secrets are too easy to guess.
MIN_SECRET_LENGTH: Final = 16


def signing_keys(secret: str) -> tuple[bytes, ...]:
    """The HMAC keys a Polar secret stands for, as Polar's SDKs try them: the
    base64 after whsec_ (Standard Webhooks, endpoints whose secret Polar made
    on or after 2026-09-08), and the secret's own UTF-8 bytes (Polar's first
    scheme, which `polar webhook listen` still signs with). Both need the
    secret. Raises ValueError for a secret too short to be one."""
    if len(secret) < MIN_SECRET_LENGTH:
        raise ValueError(f"a Polar webhook secret has at least {MIN_SECRET_LENGTH} characters")
    try:
        standard = base64.b64decode(secret.removeprefix(SECRET_PREFIX), validate=True)
    except binascii.Error:
        return (secret.encode(),)
    return (standard, secret.encode())


def is_valid_signature(
    *,
    keys: Sequence[bytes],
    webhook_id: str,
    timestamp: str,
    signatures: str,
    body: bytes,
    now: datetime,
) -> bool:
    """Whether one of the delivery's v1 signatures signs its id, timestamp and
    raw body with one of the keys, and the timestamp is within the tolerance
    of now. `signatures` is the webhook-signature header: space-separated
    entries, one per secret while a secret rotates."""
    if not (timestamp.isascii() and timestamp.isdigit()):
        return False
    if abs(now.timestamp() - int(timestamp)) > SIGNATURE_TOLERANCE.total_seconds():
        return False
    signed = f"{webhook_id}.{timestamp}.".encode() + body
    expected = [base64.b64encode(hmac.new(key, signed, hashlib.sha256).digest()) for key in keys]
    return any(
        version == "v1" and hmac.compare_digest(signature.encode(), candidate)
        for version, _, signature in (entry.partition(",") for entry in signatures.split())
        for candidate in expected
    )
