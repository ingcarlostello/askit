"""Row-Level Security on test_question_counts (migration 0009) and
monthly_question_counts (0010), tested on its own: the queries here are
deliberately unfiltered, so only the policy keeps businesses apart (rules, 16).
Test my bot counts in the first from 8.1d; the link in the second from 8.2c."""

from datetime import UTC, date, datetime
from uuid import UUID

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.core.db import bind_business
from askit_api.limits import models
from tests.suggestions.seed import seed_business

pytestmark = pytest.mark.db

type Sessions = async_sessionmaker[AsyncSession]

DAY = date(2026, 11, 13)
NOVEMBER = datetime(2026, 11, 1, tzinfo=UTC)
DECEMBER = datetime(2026, 12, 1, tzinfo=UTC)
JANUARY = datetime(2027, 1, 1, tzinfo=UTC)


@pytest.fixture
async def two_counts(db_engine: AsyncEngine) -> tuple[UUID, UUID]:
    """Each business asked 3 test questions today, and 3 this month."""
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")
        fogon = await seed_business(connection, "user_owner_b")
        for business_id in (terraza, fogon):
            await connection.execute(
                text(
                    "INSERT INTO test_question_counts (business_id, day, questions)"
                    " VALUES (:business_id, :day, 3)"
                ),
                {"business_id": business_id, "day": DAY},
            )
            await connection.execute(
                text(
                    "INSERT INTO monthly_question_counts"
                    " (business_id, period_start, period_end, questions)"
                    " VALUES (:business_id, :start, :end, 3)"
                ),
                {"business_id": business_id, "start": NOVEMBER, "end": DECEMBER},
            )
    return terraza, fogon


async def test_a_bound_session_sees_only_its_business_count(
    app_sessions: Sessions, two_counts: tuple[UUID, UUID]
) -> None:
    terraza, _ = two_counts

    async with app_sessions() as session:
        await bind_business(session, terraza)
        found = (await session.scalars(select(models.TestQuestionCount.business_id))).all()

    assert found == [terraza]


async def test_an_unbound_session_sees_no_count(
    app_sessions: Sessions, two_counts: tuple[UUID, UUID]
) -> None:
    async with app_sessions() as session:
        found = (await session.scalars(select(models.TestQuestionCount.business_id))).all()

    assert found == []


async def test_a_bound_session_cannot_count_for_another_business(
    app_sessions: Sessions, two_counts: tuple[UUID, UUID]
) -> None:
    terraza, fogon = two_counts

    async with app_sessions() as session:
        await bind_business(session, terraza)
        session.add(
            models.TestQuestionCount(business_id=fogon, day=date(2026, 11, 14), questions=1)
        )
        with pytest.raises(DBAPIError, match="row-level security"):
            await session.flush()


async def test_the_app_role_cannot_delete_a_count(
    app_sessions: Sessions, two_counts: tuple[UUID, UUID]
) -> None:
    terraza, _ = two_counts

    async with app_sessions() as session:
        await bind_business(session, terraza)
        with pytest.raises(DBAPIError, match="permission denied"):
            await session.execute(text("DELETE FROM test_question_counts"))


async def test_a_bound_session_sees_only_its_business_month(
    app_sessions: Sessions, two_counts: tuple[UUID, UUID]
) -> None:
    terraza, _ = two_counts

    async with app_sessions() as session:
        await bind_business(session, terraza)
        found = (await session.scalars(select(models.MonthlyQuestionCount.business_id))).all()

    assert found == [terraza]


async def test_an_unbound_session_sees_no_month(
    app_sessions: Sessions, two_counts: tuple[UUID, UUID]
) -> None:
    async with app_sessions() as session:
        found = (await session.scalars(select(models.MonthlyQuestionCount.business_id))).all()

    assert found == []


async def test_a_bound_session_cannot_count_the_month_for_another_business(
    app_sessions: Sessions, two_counts: tuple[UUID, UUID]
) -> None:
    terraza, fogon = two_counts

    async with app_sessions() as session:
        await bind_business(session, terraza)
        session.add(
            models.MonthlyQuestionCount(
                business_id=fogon, period_start=DECEMBER, period_end=JANUARY, questions=1
            )
        )
        with pytest.raises(DBAPIError, match="row-level security"):
            await session.flush()


async def test_the_app_role_cannot_delete_a_month(
    app_sessions: Sessions, two_counts: tuple[UUID, UUID]
) -> None:
    terraza, _ = two_counts

    async with app_sessions() as session:
        await bind_business(session, terraza)
        with pytest.raises(DBAPIError, match="permission denied"):
            await session.execute(text("DELETE FROM monthly_question_counts"))
