"""The visitor token (plan, 8.2; ADR 0008): who a visitor is, for the spam
guard only. The API signs it with VISITOR_TOKEN_SECRET; the web keeps it in the
visitor's cookie and in the page's memory. It is never stored or logged."""

import base64
import hashlib
import hmac
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Final

VISITOR_TOKEN_LIFETIME: Final = timedelta(hours=24)
_VERSION: Final = "v1"


@dataclass(frozen=True)
class VisitorToken:
    visitor_id: str
    # To the second, as the token carries it.
    issued_at: datetime
    # What the visitor's browser keeps: "v1.<id>.<issued at>.<signature>".
    value: str

    @property
    def expires_at(self) -> datetime:
        return self.issued_at + VISITOR_TOKEN_LIFETIME


def new_visitor_id() -> str:
    return secrets.token_urlsafe(16)


def sign_visitor_token(visitor_id: str, issued_at: datetime, secret: bytes) -> VisitorToken:
    seconds = int(issued_at.timestamp())
    payload = f"{_VERSION}.{visitor_id}.{seconds}"
    return VisitorToken(
        visitor_id=visitor_id,
        issued_at=datetime.fromtimestamp(seconds, UTC),
        value=f"{payload}.{_signature(payload, secret)}",
    )


def read_visitor_token(value: str, secret: bytes, now: datetime) -> VisitorToken | None:
    """The token, if the API signed it and it hasn't expired; None for anything
    else, which then gets a new one."""
    parts = value.split(".")
    if len(parts) != 4 or parts[0] != _VERSION:
        return None
    if not (parts[2].isascii() and parts[2].isdigit()):
        return None
    payload, signature = ".".join(parts[:3]), parts[3]
    if not hmac.compare_digest(signature, _signature(payload, secret)):
        return None
    token = VisitorToken(
        visitor_id=parts[1],
        issued_at=datetime.fromtimestamp(int(parts[2]), UTC),
        value=value,
    )
    return token if token.issued_at <= now < token.expires_at else None


def _signature(payload: str, secret: bytes) -> str:
    digest = hmac.digest(secret, payload.encode(), hashlib.sha256)
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
