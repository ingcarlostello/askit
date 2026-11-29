import time
from collections.abc import Callable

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


async def test_reads_the_email_claim_clerk_adds() -> None:
    user = await verify_session_token(
        issue_token("user_123", claims={"email": "ana@example.com"}),
        StaticSigningKeySource(),
        AUTHORIZED_PARTIES,
    )

    assert user == AuthenticatedUser(user_id="user_123", email="ana@example.com")


@pytest.mark.parametrize("email", ["", "not-an-address", 42, "a@" + "b" * 260])
async def test_an_email_claim_that_isnt_one_is_left_out(email: object) -> None:
    user = await verify_session_token(
        issue_token("user_123", claims={"email": email}),
        StaticSigningKeySource(),
        AUTHORIZED_PARTIES,
    )

    assert user.email is None


@pytest.mark.parametrize(
    ("fva", "age"),
    [
        ([3, -1], 3),
        ([0, 0], 0),
        # The first factor was never verified in this session.
        ([-1, -1], None),
        (None, None),
        ([], None),
        (["3", -1], None),
        ([True, -1], None),
    ],
)
async def test_reads_how_long_ago_the_first_factor_was_verified(
    fva: object, age: int | None
) -> None:
    user = await verify_session_token(
        issue_token("user_123", claims={"fva": fva}),
        StaticSigningKeySource(),
        AUTHORIZED_PARTIES,
    )

    assert user.first_factor_age_minutes == age


async def test_accepts_a_token_without_an_authorized_party() -> None:
    user = await verify_session_token(
        issue_token("user_123", claims={"azp": None}), StaticSigningKeySource(), AUTHORIZED_PARTIES
    )

    assert user.user_id == "user_123"


type Claims = Callable[[int], dict[str, object]]


# Each case builds its claims from the time the test runs, not the time the
# tests were collected: a long suite would otherwise turn "not yet valid" valid.
@pytest.mark.parametrize(
    "claims",
    [
        pytest.param(lambda now: {"exp": now - 60}, id="expired"),
        pytest.param(lambda now: {"nbf": now + 60}, id="not-yet-valid"),
        pytest.param(lambda _now: {"exp": None}, id="no-expiry"),
        pytest.param(lambda _now: {"sub": None}, id="no-user"),
        pytest.param(lambda _now: {"sid": None}, id="no-session"),
        pytest.param(lambda _now: {"sub": ""}, id="empty-user"),
        pytest.param(lambda _now: {"azp": "https://evil.example"}, id="foreign-origin"),
        pytest.param(lambda _now: {"sts": "pending"}, id="pending-session"),
    ],
)
async def test_rejects_a_token_with_bad_claims(claims: Claims) -> None:
    with pytest.raises(UnauthorizedError):
        await verify_session_token(
            issue_token(claims=claims(int(time.time()))),
            StaticSigningKeySource(),
            AUTHORIZED_PARTIES,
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
