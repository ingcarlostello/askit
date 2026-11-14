"""Test my bot's count with its own business_id filter, tested without
Row-Level Security: as the owner role, which the policies don't apply to
(rules, 16)."""

from datetime import date

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from askit_api.limits import repository
from tests.suggestions.seed import seed_business

pytestmark = pytest.mark.db

DAY = date(2026, 11, 14)


async def test_reserves_up_to_the_limit_for_each_business_and_gives_back(
    db_engine: AsyncEngine,
) -> None:
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")
        fogon = await seed_business(connection, "user_owner_b")

    async with AsyncSession(db_engine) as session:
        reserved = [
            await repository.reserve_test_question(session, terraza, DAY, 2) for _ in range(3)
        ]
        other = await repository.reserve_test_question(session, fogon, DAY, 2)
        await repository.give_back_test_question(session, terraza, DAY)
        after = await repository.count_test_questions(session, terraza, DAY)
        tomorrow = await repository.count_test_questions(session, terraza, date(2026, 11, 15))

    assert reserved == [1, 2, None]
    assert other == 1
    assert (after, tomorrow) == (1, 0)


async def test_giving_back_never_goes_below_zero(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")

    async with AsyncSession(db_engine) as session:
        await repository.give_back_test_question(session, terraza, DAY)
        assert await repository.count_test_questions(session, terraza, DAY) == 0
