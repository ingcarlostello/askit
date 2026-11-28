"""The limits' counts with their own business_id filter, tested without
Row-Level Security: as the owner role, which the policies don't apply to
(rules, 16)."""

from datetime import UTC, date, datetime

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from askit_api.limits import repository
from askit_api.limits.helpers import Period
from askit_api.limits.repository import MonthlyReservation
from tests.suggestions.seed import seed_business

pytestmark = pytest.mark.db

DAY = date(2026, 11, 14)
NOVEMBER = Period(datetime(2026, 11, 1, tzinfo=UTC), datetime(2026, 12, 1, tzinfo=UTC))
DECEMBER = Period(datetime(2026, 12, 1, tzinfo=UTC), datetime(2027, 1, 1, tzinfo=UTC))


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


async def test_reserves_the_month_up_to_the_limit_for_each_business_and_gives_back(
    db_engine: AsyncEngine,
) -> None:
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")
        fogon = await seed_business(connection, "user_owner_b")

    async with AsyncSession(db_engine) as session:
        reserved = [
            await repository.reserve_monthly_question(session, terraza, NOVEMBER, limit=2)
            for _ in range(3)
        ]
        other = await repository.reserve_monthly_question(session, fogon, NOVEMBER, limit=2)
        await repository.give_back_monthly_question(session, terraza, NOVEMBER)
        after = await repository.count_monthly_questions(session, terraza, NOVEMBER)

    assert [None if r is None else r.questions for r in reserved] == [1, 2, None]
    assert other == MonthlyReservation(questions=1, is_near_sent=False, is_reached_sent=False)
    assert after == 1


async def test_a_reservation_says_which_warnings_were_claimed_and_one_claim_wins(
    db_engine: AsyncEngine,
) -> None:
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")
        fogon = await seed_business(connection, "user_owner_b")
    now = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)

    async with AsyncSession(db_engine) as session:
        for _ in range(4):
            await repository.reserve_monthly_question(session, terraza, NOVEMBER, limit=5)
        await repository.reserve_monthly_question(session, fogon, NOVEMBER, limit=5)
        # 4 of 5: the 80 %, claimed once; the 100 % not reached yet.
        near = [
            await repository.claim_limit_warning(
                session, terraza, NOVEMBER, level="near", limit=5, now=now
            )
            for _ in range(2)
        ]
        too_early = await repository.claim_limit_warning(
            session, terraza, NOVEMBER, level="reached", limit=5, now=now
        )
        # Another business's count never reaches it.
        other = await repository.claim_limit_warning(
            session, fogon, NOVEMBER, level="near", limit=5, now=now
        )
        fifth = await repository.reserve_monthly_question(session, terraza, NOVEMBER, limit=5)

    assert (near, too_early, other) == ([True, False], False, False)
    assert fifth == MonthlyReservation(questions=5, is_near_sent=True, is_reached_sent=False)


async def test_each_month_starts_its_own_count_and_keeps_its_end(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")

    async with AsyncSession(db_engine) as session:
        for _ in range(2):
            await repository.reserve_monthly_question(session, terraza, NOVEMBER, limit=2)
        december = await repository.reserve_monthly_question(session, terraza, DECEMBER, limit=2)
        ends = (
            await session.scalars(
                text(
                    "SELECT period_end FROM monthly_question_counts WHERE business_id = :id"
                    " ORDER BY period_start"
                ),
                {"id": terraza},
            )
        ).all()

    assert december is not None
    assert december.questions == 1
    assert ends == [NOVEMBER.end, DECEMBER.end]


async def test_giving_back_the_month_never_goes_below_zero(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")

    async with AsyncSession(db_engine) as session:
        await repository.give_back_monthly_question(session, terraza, NOVEMBER)
        assert await repository.count_monthly_questions(session, terraza, NOVEMBER) == 0
