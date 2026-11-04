import pytest
from sqlalchemy.ext.asyncio import AsyncEngine

from tests.documents.seed import SeededBusiness, seed_business


@pytest.fixture
async def businesses(db_engine: AsyncEngine) -> tuple[SeededBusiness, SeededBusiness]:
    async with db_engine.begin() as connection:
        return (
            await seed_business(connection, "user_owner_a"),
            await seed_business(connection, "user_owner_b"),
        )
