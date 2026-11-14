"""Test my bot's daily count. Every function takes the business explicitly and
filters by it in SQL, on top of Row-Level Security (rules, 16)."""

from datetime import date
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.limits.models import TestQuestionCount


async def count_test_questions(session: AsyncSession, business_id: UUID, day: date) -> int:
    statement = select(TestQuestionCount.questions).where(
        TestQuestionCount.business_id == business_id, TestQuestionCount.day == day
    )
    return (await session.scalar(statement)) or 0


async def reserve_test_question(
    session: AsyncSession, business_id: UUID, day: date, per_day: int
) -> int | None:
    """Counts one more question for the business if it has any left that day:
    the new count, or None at the limit. One statement, so two questions at
    once can't both take the last place: the second waits for the first's row
    and sees it full."""
    statement = (
        insert(TestQuestionCount)
        .values(business_id=business_id, day=day, questions=1)
        .on_conflict_do_update(
            index_elements=[TestQuestionCount.business_id, TestQuestionCount.day],
            set_={"questions": TestQuestionCount.questions + 1},
            where=(TestQuestionCount.business_id == business_id)
            & (TestQuestionCount.questions < per_day),
        )
        .returning(TestQuestionCount.questions)
    )
    return await session.scalar(statement)


async def give_back_test_question(session: AsyncSession, business_id: UUID, day: date) -> None:
    await session.execute(
        update(TestQuestionCount)
        .where(
            TestQuestionCount.business_id == business_id,
            TestQuestionCount.day == day,
            TestQuestionCount.questions > 0,
        )
        .values(questions=TestQuestionCount.questions - 1)
    )
