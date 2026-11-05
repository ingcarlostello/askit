import pytest
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.documents.processing import DocumentProcessor
from tests.conftest import FakeEmbeddings, InMemoryStorage
from tests.documents.seed import SeededBusiness, seed_business


@pytest.fixture
async def businesses(db_engine: AsyncEngine) -> tuple[SeededBusiness, SeededBusiness]:
    async with db_engine.begin() as connection:
        return (
            await seed_business(connection, "user_owner_a"),
            await seed_business(connection, "user_owner_b"),
        )


@pytest.fixture
def processor(
    app_sessions: async_sessionmaker[AsyncSession],
    storage: InMemoryStorage,
    embeddings: FakeEmbeddings,
) -> DocumentProcessor:
    """The background task as the API builds it: askit_app sessions, so
    Row-Level Security applies, with fakes for R2 and Voyage."""
    return DocumentProcessor(app_sessions, storage, embeddings)
