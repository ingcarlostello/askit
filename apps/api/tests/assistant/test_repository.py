"""The repository's own business_id filter, tested without Row-Level Security:
as the owner role, which the policies don't apply to (rules, 16)."""

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from askit_api.assistant import repository
from tests.assistant.seed import seed_settings
from tests.suggestions.seed import seed_business

pytestmark = pytest.mark.db


async def test_finds_only_the_settings_of_the_business_asked_for(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")
        fogon = await seed_business(connection, "user_owner_b")
        await seed_settings(connection, fogon, "El Fogón")

    async with AsyncSession(db_engine) as session:
        assert await repository.find_settings(session, terraza) is None
        found = await repository.find_settings(session, fogon)

    assert found is not None
    assert found.name == "El Fogón"
