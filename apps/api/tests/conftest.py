import asyncio
import os
import time
from collections.abc import AsyncIterator, Awaitable, Callable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import NoReturn

import jwt
import pytest
from alembic import command
from alembic.config import Config
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from jwt import PyJWK
from jwt.algorithms import RSAAlgorithm
from pydantic import SecretStr
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.chat.router import get_llm_provider
from askit_api.core.auth import get_signing_key_source
from askit_api.core.config import Settings
from askit_api.core.db import create_engine, create_session_factory
from askit_api.documents.constants import EMBEDDING_DIMENSIONS
from askit_api.documents.router import get_embedding_provider, get_file_storage
from askit_api.email.base import EmailError, EmailMessage
from askit_api.llm.base import LlmCompletion, LlmError
from askit_api.main import create_app

INTERNAL_SECRET = "test-internal-secret-0123456789abcdef"
WEB_ORIGIN = "http://localhost:3000"
TEST_STORAGE_MB = 1
TEST_SIMILARITY_THRESHOLD = 0.3
# Small, so the demo's and Test my bot's daily limits are easy to reach in tests.
TEST_DEMO_QUESTIONS_PER_DAY = 3
TEST_BOT_QUESTIONS_PER_DAY = 5
TEST_SPAM_BLOCK_MINUTES = 60
# Small, so a link's month is easy to use up in tests.
TEST_MONTHLY_QUESTION_LIMIT = 3
TEST_VISITOR_TOKEN_SECRET = "test-visitor-token-secret-0123456789abcdef"
# The accounts the tests use the dashboard as. The demo's visitors (user_visitor,
# user_other, user_a…) aren't on it: the demo is open to anyone signed in.
TEST_DASHBOARD_OWNER_IDS = [
    "user_owner_a",
    "user_owner_b",
    "user_owner_fogon",
    "user_terraza_admin",
]
# Never fetched: tests replace the key source with a local key.
TEST_JWKS_URL = "https://example.clerk.accounts.dev/.well-known/jwks.json"
API_DIR = Path(__file__).resolve().parents[1]

# Tests that touch the database run against a real Postgres (rules, 18): a Neon
# branch reserved for tests. Migrations, cleanup and checks use the owner role;
# the API under test connects as askit_app, so Row-Level Security applies as in
# production. Both URLs are needed; without them the database tests are skipped,
# except in CI, where that fails the run (GitHub Actions sets CI=true).
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")
TEST_APP_DATABASE_URL = os.environ.get("TEST_APP_DATABASE_URL")
IS_CI = os.environ.get("CI") == "true"


def stop_without_database(reason: str) -> NoReturn:
    """Skips a database test locally; in CI, fails it, so a run can't pass
    with Row-Level Security untested."""
    if IS_CI:
        pytest.fail(reason, pytrace=False)
    pytest.skip(reason)


# Stands in for the Clerk instance: signs the tokens the tests send.
TEST_SIGNING_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
TEST_JWK = PyJWK(
    RSAAlgorithm.to_jwk(TEST_SIGNING_KEY.public_key(), as_dict=True), algorithm="RS256"
)


class StaticSigningKeySource:
    async def get_signing_key(self, token: str) -> PyJWK:
        return TEST_JWK


def issue_token(
    user_id: str = "user_owner_a",
    *,
    key: RSAPrivateKey | str = TEST_SIGNING_KEY,
    algorithm: str = "RS256",
    claims: Mapping[str, object] | None = None,
) -> str:
    """A Clerk-like session token. `claims` overrides the defaults; a claim set
    to None is left out."""
    now = int(time.time())
    payload: dict[str, object] = {
        "sub": user_id,
        "sid": "sess_test",
        "azp": WEB_ORIGIN,
        "iat": now,
        "nbf": now,
        "exp": now + 60,
        **(claims or {}),
    }
    return jwt.encode(
        {name: value for name, value in payload.items() if value is not None},
        key,
        algorithm=algorithm,
    )


def bearer(user_id: str = "user_owner_a") -> dict[str, str]:
    return {"Authorization": f"Bearer {issue_token(user_id)}"}


class InMemoryStorage:
    """Stands in for R2: tests never call real external services (rules, 18)."""

    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}

    async def put(self, key: str, data: bytes, content_type: str) -> None:
        self.objects[key] = data

    async def get(self, key: str) -> bytes:
        return self.objects[key]

    async def delete(self, key: str) -> None:
        self.objects.pop(key, None)

    async def delete_prefix(self, prefix: str) -> int:
        keys = [key for key in self.objects if key.startswith(prefix)]
        for key in keys:
            del self.objects[key]
        return len(keys)


class FakeEmbeddings:
    """Stands in for Voyage (rules, 18). A text's vector repeats the text's
    length, so runs are repeatable and a test can tell vectors apart."""

    model = "fake-embeddings"

    def __init__(self) -> None:
        self.calls: list[list[str]] = []
        self.queries: list[str] = []
        # Set by a test: awaited in the middle of a call, or raised by it.
        self.during_call: Callable[[], Awaitable[None]] | None = None
        self.error: Exception | None = None
        # Set by a test: the vector every question gets, or each question's own.
        self.query_vector: list[float] | None = None
        self.vectors: dict[str, list[float]] = {}

    async def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        self.calls.append(list(texts))
        if self.during_call is not None:
            await self.during_call()
        if self.error is not None:
            raise self.error
        return [[float(len(text))] * EMBEDDING_DIMENSIONS for text in texts]

    async def embed_query(self, text: str) -> list[float]:
        self.queries.append(text)
        if self.error is not None:
            raise self.error
        if text in self.vectors:
            return self.vectors[text]
        return self.query_vector or [float(len(text))] * EMBEDDING_DIMENSIONS

    async def embed_queries(self, texts: Sequence[str]) -> list[list[float]]:
        return [await self.embed_query(text) for text in texts]


class FakeLlm:
    """Stands in for DeepSeek (rules, 18). Each call takes the next reply of
    its kind: with passages in the prompt, or without documents."""

    model = "deepseek-flash"

    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []
        self.with_documents_replies: list[str] = []
        self.without_documents_replies: list[str] = []
        # Set by a test: raised by every call, as if DeepSeek couldn't be reached.
        self.error: LlmError | None = None
        # Set by a test: how long every call takes, as with a slow DeepSeek.
        self.delay_seconds = 0.0

    async def complete_json(self, *, system: str, user: str, max_tokens: int) -> LlmCompletion:
        self.calls.append((system, user))
        if self.delay_seconds:
            await asyncio.sleep(self.delay_seconds)
        if self.error is not None:
            raise self.error
        replies = (
            self.with_documents_replies if "<passage" in user else self.without_documents_replies
        )
        return LlmCompletion(
            content=replies.pop(0) if replies else "",
            model=self.model,
            finish_reason="stop",
            input_tokens=1000,
            cached_input_tokens=0,
            output_tokens=100,
            latency_ms=5,
        )


class FakeEmail:
    """Stands in for Resend (rules, 18): keeps what it was asked to send."""

    def __init__(self) -> None:
        self.sent: list[EmailMessage] = []
        # Set by a test: raised by every send, as when Resend refuses it.
        self.error: EmailError | None = None

    async def send(self, message: EmailMessage) -> None:
        if self.error is not None:
            raise self.error
        self.sent.append(message)


def make_settings(database_url: str | None = None) -> Settings:
    return Settings(
        # Unused by tests that don't touch the database: the engine connects lazily.
        database_url=database_url or "postgresql://unused:unused@localhost:5432/unused",
        internal_api_secret=SecretStr(INTERNAL_SECRET),
        allowed_origins=[WEB_ORIGIN],
        clerk_jwks_url=TEST_JWKS_URL,
        # Never used: tests replace the storage with InMemoryStorage.
        r2_account_id="test-account",
        r2_access_key_id=SecretStr("test-key"),
        r2_secret_access_key=SecretStr("test-secret"),
        r2_bucket="test-bucket",
        # Small, so the storage limit is easy to reach in tests.
        max_storage_mb=TEST_STORAGE_MB,
        # Never used: tests replace the provider with FakeEmbeddings.
        voyage_api_key=SecretStr("test-voyage-key"),
        # Never used: tests replace the provider with FakeLlm.
        deepseek_api_key=SecretStr("test-deepseek-key"),
        deepseek_model="deepseek-flash",
        similarity_threshold=TEST_SIMILARITY_THRESHOLD,
        demo_questions_per_day=TEST_DEMO_QUESTIONS_PER_DAY,
        test_questions_per_day=TEST_BOT_QUESTIONS_PER_DAY,
        spam_block_minutes=TEST_SPAM_BLOCK_MINUTES,
        monthly_question_limit=TEST_MONTHLY_QUESTION_LIMIT,
        visitor_token_secret=SecretStr(TEST_VISITOR_TOKEN_SECRET),
        dashboard_owner_ids=TEST_DASHBOARD_OWNER_IDS,
    )


@pytest.fixture
def storage() -> InMemoryStorage:
    return InMemoryStorage()


@pytest.fixture
def embeddings() -> FakeEmbeddings:
    return FakeEmbeddings()


@pytest.fixture
def llm() -> FakeLlm:
    return FakeLlm()


@pytest.fixture
async def app(
    storage: InMemoryStorage, embeddings: FakeEmbeddings, llm: FakeLlm
) -> AsyncIterator[FastAPI]:
    app = create_app(make_settings(TEST_APP_DATABASE_URL))
    app.dependency_overrides[get_signing_key_source] = StaticSigningKeySource
    app.dependency_overrides[get_file_storage] = lambda: storage
    app.dependency_overrides[get_embedding_provider] = lambda: embeddings
    app.dependency_overrides[get_llm_provider] = lambda: llm
    # Runs the lifespan, so the app's engine is disposed after each test.
    async with app.router.lifespan_context(app):
        yield app


@pytest.fixture
async def client(app: FastAPI) -> AsyncIterator[AsyncClient]:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client


@pytest.fixture(scope="session")
def migrated_database_url() -> Iterator[str]:
    if TEST_DATABASE_URL is None or TEST_APP_DATABASE_URL is None:
        stop_without_database("TEST_DATABASE_URL and TEST_APP_DATABASE_URL are not both set")
    config = Config(str(API_DIR / "alembic.ini"))
    config.attributes["database_url"] = TEST_DATABASE_URL
    command.upgrade(config, "head")
    yield TEST_DATABASE_URL


@pytest.fixture
async def db_engine(migrated_database_url: str) -> AsyncIterator[AsyncEngine]:
    """Owner connection: empties the tables before each test and checks results.

    The tables are listed one by one: a new table that references them makes
    this fail loudly instead of being emptied by a silent CASCADE.
    """
    engine = create_engine(migrated_database_url)
    async with engine.begin() as connection:
        await connection.execute(
            text(
                "TRUNCATE waitlist_entries, businesses, documents, chunks, conversations, messages,"
                " suggested_questions, demo_question_counts, assistant_settings,"
                " test_question_counts, channel_settings, monthly_question_counts, widget_logos,"
                " accounts, subscriptions, processed_webhook_events, deleted_accounts,"
                " retired_public_slugs, uncovered_groups, uncovered_questions"
            )
        )
    yield engine
    await engine.dispose()


@pytest.fixture
async def app_sessions(db_engine: AsyncEngine) -> AsyncIterator[async_sessionmaker[AsyncSession]]:
    """Sessions as askit_app, built like the API's, so Row-Level Security applies."""
    if TEST_APP_DATABASE_URL is None:
        stop_without_database("TEST_APP_DATABASE_URL is not set")
    engine = create_engine(TEST_APP_DATABASE_URL)
    yield create_session_factory(engine)
    await engine.dispose()
