"""Row-Level Security on test_question_counts (migration 0009), tested on its
own: the queries here are deliberately unfiltered, so only the policy keeps
businesses apart (rules, 16). Test my bot counts in it from 8.1d."""

from datetime import date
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


@pytest.fixture
async def two_counts(db_engine: AsyncEngine) -> tuple[UUID, UUID]:
    """Each business asked 3 test questions today."""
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
