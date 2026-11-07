import pytest
from sqlalchemy.ext.asyncio import AsyncEngine

from tests.conversations.seed import SeededConversation, seed_conversation


@pytest.fixture
async def two_businesses(db_engine: AsyncEngine) -> tuple[SeededConversation, SeededConversation]:
    async with db_engine.begin() as connection:
        return (
            await seed_conversation(connection, "user_owner_a"),
            await seed_conversation(connection, "user_owner_b"),
        )
