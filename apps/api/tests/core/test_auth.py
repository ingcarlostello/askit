import time

import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt import PyJWK
from jwt.exceptions import PyJWKClientConnectionError

from askit_api.core.auth import AuthenticatedUser, verify_session_token
from askit_api.core.errors import UnauthorizedError
from tests.conftest import WEB_ORIGIN, StaticSigningKeySource, issue_token

AUTHORIZED_PARTIES = [WEB_ORIGIN]


class UnreachableKeySource:
    async def get_signing_key(self, token: str) -> PyJWK:
        raise PyJWKClientConnectionError("Clerk is down")


async def test_accepts_a_valid_token_and_returns_the_clerk_user_id() -> None:
    user = await verify_session_token(
        issue_token("user_123"), StaticSigningKeySource(), AUTHORIZED_PARTIES
    )

    assert user == AuthenticatedUser(user_id="user_123")


async def test_accepts_a_token_without_an_authorized_party() -> None:
    user = await verify_session_token(
        issue_token("user_123", claims={"azp": None}), StaticSigningKeySource(), AUTHORIZED_PARTIES
    )

    assert user.user_id == "user_123"


@pytest.mark.parametrize(
    "claims",
    [
        pytest.param({"exp": int(time.time()) - 60}, id="expired"),
        pytest.param({"nbf": int(time.time()) + 60}, id="not-yet-valid"),
        pytest.param({"exp": None}, id="no-expiry"),
        pytest.param({"sub": None}, id="no-user"),
        pytest.param({"sid": None}, id="no-session"),
        pytest.param({"sub": ""}, id="empty-user"),
        pytest.param({"azp": "https://evil.example"}, id="foreign-origin"),
        pytest.param({"sts": "pending"}, id="pending-session"),
    ],
)
async def test_rejects_a_token_with_bad_claims(claims: dict[str, object]) -> None:
    with pytest.raises(UnauthorizedError):
        await verify_session_token(
            issue_token(claims=claims), StaticSigningKeySource(), AUTHORIZED_PARTIES
        )


async def test_rejects_a_token_signed_with_another_key() -> None:
    other_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    with pytest.raises(UnauthorizedError):
        await verify_session_token(
            issue_token(key=other_key), StaticSigningKeySource(), AUTHORIZED_PARTIES
        )


async def test_rejects_a_token_signed_with_a_shared_secret() -> None:
    token = issue_token(key="a-shared-secret-that-is-long-enough", algorithm="HS256")

    with pytest.raises(UnauthorizedError):
        await verify_session_token(token, StaticSigningKeySource(), AUTHORIZED_PARTIES)


async def test_rejects_a_malformed_token() -> None:
    with pytest.raises(UnauthorizedError):
        await verify_session_token("not-a-token", StaticSigningKeySource(), AUTHORIZED_PARTIES)


async def test_an_unreachable_clerk_is_an_outage_not_a_bad_token() -> None:
    with pytest.raises(PyJWKClientConnectionError):
        await verify_session_token(issue_token(), UnreachableKeySource(), AUTHORIZED_PARTIES)
