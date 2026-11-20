"""The tokens the API signs with VISITOR_TOKEN_SECRET. Each kind starts with its
own version, which the signature covers, so one is never read as the other.

- The visitor token (plan, 8.2; ADR 0008): who a visitor is, for the spam guard
  only. The web keeps it in the visitor's cookie and in the page's memory.
- The embed token (plan, 8.3d; ADR 0009): which widget a window belongs to and
  the site that hosts it, so every question is checked against the widget's
  current sites. The window keeps it in memory.

Neither is ever stored or logged."""

import base64
import binascii
import hashlib
import hmac
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Final

VISITOR_TOKEN_LIFETIME: Final = timedelta(hours=24)
EMBED_TOKEN_LIFETIME: Final = timedelta(hours=12)
_VERSION: Final = "v1"
_EMBED_VERSION: Final = "e1"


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


@dataclass(frozen=True)
class EmbedToken:
    public_key: str
    # The origin of the page that hosts the widget.
    site: str
    issued_at: datetime
    # What the window keeps: "e1.<key>.<site, base64url>.<issued at>.<signature>".
    value: str

    @property
    def expires_at(self) -> datetime:
        return self.issued_at + EMBED_TOKEN_LIFETIME


def sign_embed_token(public_key: str, site: str, issued_at: datetime, secret: bytes) -> EmbedToken:
    seconds = int(issued_at.timestamp())
    payload = f"{_EMBED_VERSION}.{public_key}.{_encode(site)}.{seconds}"
    return EmbedToken(
        public_key=public_key,
        site=site,
        issued_at=datetime.fromtimestamp(seconds, UTC),
        value=f"{payload}.{_signature(payload, secret)}",
    )


def read_embed_token(value: str, secret: bytes, now: datetime) -> EmbedToken | None:
    """The token, if the API signed it and it hasn't expired; None for anything
    else, which the window answers by asking to reload the page."""
    parts = value.split(".")
    if len(parts) != 5 or parts[0] != _EMBED_VERSION:
        return None
    if not (parts[3].isascii() and parts[3].isdigit()):
        return None
    payload, signature = ".".join(parts[:4]), parts[4]
    if not hmac.compare_digest(signature, _signature(payload, secret)):
        return None
    site = _decode(parts[2])
    if site is None:
        return None
    token = EmbedToken(
        public_key=parts[1],
        site=site,
        issued_at=datetime.fromtimestamp(int(parts[3]), UTC),
        value=value,
    )
    return token if token.issued_at <= now < token.expires_at else None


def _signature(payload: str, secret: bytes) -> str:
    digest = hmac.digest(secret, payload.encode(), hashlib.sha256)
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode()


def _encode(text: str) -> str:
    """Base64url without padding: an origin has dots and colons of its own."""
    return base64.urlsafe_b64encode(text.encode()).rstrip(b"=").decode()


def _decode(text: str) -> str | None:
    try:
        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4)).decode()
    except (binascii.Error, UnicodeDecodeError):
        return None
