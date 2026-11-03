import os
from collections.abc import AsyncIterator, Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import SecretStr
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.core.config import Settings
from askit_api.core.db import create_engine
from askit_api.main import create_app

INTERNAL_SECRET = "test-internal-secret-0123456789abcdef"
API_DIR = Path(__file__).resolve().parents[1]

# Tests that touch the database run against a real Postgres (rules, 18): a Neon
# branch reserved for tests, connected as the owner role. They are skipped when
# TEST_DATABASE_URL is not set.
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")


def make_settings(database_url: str | None = None) -> Settings:
    return Settings(
        # Unused by tests that don't touch the database: the engine connects lazily.
        database_url=database_url or "postgresql://unused:unused@localhost:5432/unused",
        internal_api_secret=SecretStr(INTERNAL_SECRET),
        allowed_origins=["http://localhost:3000"],
    )


@pytest.fixture
def app() -> FastAPI:
    return create_app(make_settings(TEST_DATABASE_URL))


@pytest.fixture
async def client(app: FastAPI) -> AsyncIterator[AsyncClient]:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client


@pytest.fixture(scope="session")
def migrated_database_url() -> Iterator[str]:
    if TEST_DATABASE_URL is None:
        pytest.skip("TEST_DATABASE_URL is not set")
    config = Config(str(API_DIR / "alembic.ini"))
    config.attributes["database_url"] = TEST_DATABASE_URL
    command.upgrade(config, "head")
    yield TEST_DATABASE_URL


@pytest.fixture
async def db_engine(migrated_database_url: str) -> AsyncIterator[AsyncEngine]:
    engine = create_engine(migrated_database_url)
    async with engine.begin() as connection:
        await connection.execute(text("TRUNCATE waitlist_entries"))
    yield engine
    await engine.dispose()
