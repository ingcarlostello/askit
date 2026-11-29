"""Who is calling: Clerk session tokens are the only proof of the owner (rules, 8)."""

import asyncio
import logging
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import timedelta
from typing import Annotated, Final, Protocol

import jwt
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWK, PyJWKClient
from jwt.exceptions import PyJWKClientConnectionError, PyJWTError

from askit_api.core.config import Settings, get_settings
from askit_api.core.errors import UnauthorizedError

logger = logging.getLogger(__name__)

# Clerk session tokens live about 60 seconds; this absorbs small clock drift.
CLOCK_SKEW: Final = timedelta(seconds=5)
# Every Clerk session token carries them. `sid` also rules out other tokens the
# same keys sign (machine or template tokens), which have no session.
REQUIRED_CLAIMS: Final = ["exp", "iat", "nbf", "sub", "sid"]
JWKS_CACHE_SECONDS: Final = 300
# The longest valid address (RFC 5321), as accounts.email keeps it.
EMAIL_MAX_LENGTH: Final = 254
JWKS_TIMEOUT_SECONDS: Final = 5

# auto_error=False keeps our error body: a missing token is our 401, not FastAPI's.
bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class AuthenticatedUser:
    # Clerk user id (`sub`), only ever read from a verified token.
    user_id: str
    # The primary email, from the `email` claim both Clerk instances add (plan,
    # 8.4). None for an account without one, or an older token.
    email: str | None = None
    # Minutes since the person last proved who they are with a first factor
    # (`fva`, Clerk's session tokens v2); None if the token doesn't say.
    # Deleting the account asks for a recent one (plan, 8.7e1).
    first_factor_age_minutes: int | None = None


class SigningKeySource(Protocol):
    async def get_signing_key(self, token: str) -> PyJWK: ...


class JwksSigningKeySource:
    """Clerk's public keys from CLERK_JWKS_URL, cached and refreshed on rotation."""

    def __init__(self, jwks_url: str) -> None:
        # No network here: the keys are fetched on first use.
        self._client = PyJWKClient(
            jwks_url,
            lifespan=JWKS_CACHE_SECONDS,
            timeout=JWKS_TIMEOUT_SECONDS,
            headers={"User-Agent": "askit-api"},
        )

    async def get_signing_key(self, token: str) -> PyJWK:
        # PyJWKClient fetches with blocking urllib: keep it off the event loop (rules, 5).
        return await asyncio.to_thread(self._client.get_signing_key_from_jwt, token)


def _rejected(reason: str) -> UnauthorizedError:
    # The reason is logged, never returned: every rejection looks the same.
    logger.info("auth_rejected reason=%s", reason)
    return UnauthorizedError()


async def verify_session_token(
    token: str, keys: SigningKeySource, authorized_parties: Sequence[str]
) -> AuthenticatedUser:
    """Checks a Clerk session token's signature, algorithm, lifetime and origin."""
    try:
        key = await keys.get_signing_key(token)
        claims = jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            leeway=CLOCK_SKEW,
            options={"require": REQUIRED_CLAIMS},
        )
    except PyJWKClientConnectionError:
        # Clerk unreachable is an outage (a 500), not a bad token (rules, 15).
        raise
    except PyJWTError as error:
        raise _rejected(type(error).__name__) from None

    authorized_party = claims.get("azp")
    if authorized_party is not None and authorized_party not in authorized_parties:
        raise _rejected("azp_not_allowed")
    if claims.get("sts") == "pending":
        raise _rejected("session_pending")
    user_id = claims["sub"]
    if not isinstance(user_id, str) or not user_id:
        raise _rejected("invalid_sub")
    email = claims.get("email")
    is_email = isinstance(email, str) and "@" in email and len(email) <= EMAIL_MAX_LENGTH
    return AuthenticatedUser(
        user_id=user_id,
        email=email if is_email else None,
        first_factor_age_minutes=_first_factor_age(claims.get("fva")),
    )


def _first_factor_age(fva: object) -> int | None:
    """`fva` is [first factor's age, second factor's age] in minutes, -1 for
    one never verified in this session."""
    if not isinstance(fva, list) or not fva:
        return None
    age = fva[0]
    if isinstance(age, bool) or not isinstance(age, int) or age < 0:
        return None
    return age


def get_signing_key_source(request: Request) -> SigningKeySource:
    """Dependency: the app's key source (tests replace it with a local key)."""
    keys: SigningKeySource = request.app.state.signing_key_source
    return keys


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    keys: Annotated[SigningKeySource, Depends(get_signing_key_source)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AuthenticatedUser:
    """Dependency for dashboard endpoints: the owner behind `Authorization: Bearer`."""
    if credentials is None:
        raise _rejected("missing_token")
    return await verify_session_token(credentials.credentials, keys, settings.allowed_origins)
