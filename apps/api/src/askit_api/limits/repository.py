"""The limits' counts: Test my bot's per day, and the customers' per month.
Every function takes the business explicitly and filters by it in SQL, on top
of Row-Level Security (rules, 16)."""

from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.limits.helpers import LimitLevel, Period, level_threshold
from askit_api.limits.models import MonthlyQuestionCount, TestQuestionCount


async def count_test_questions(session: AsyncSession, business_id: UUID, day: date) -> int:
    statement = select(TestQuestionCount.questions).where(
        TestQuestionCount.business_id == business_id, TestQuestionCount.day == day
    )
    return (await session.scalar(statement)) or 0


async def has_test_questions(session: AsyncSession, business_id: UUID) -> bool:
    """Whether the business ever asked Test my bot, on any day."""
    statement = select(
        select(TestQuestionCount.business_id)
        .where(TestQuestionCount.business_id == business_id, TestQuestionCount.questions > 0)
        .exists()
    )
    return bool(await session.scalar(statement))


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


async def count_monthly_questions(session: AsyncSession, business_id: UUID, period: Period) -> int:
    statement = select(MonthlyQuestionCount.questions).where(
        MonthlyQuestionCount.business_id == business_id,
        MonthlyQuestionCount.period_start == period.start,
    )
    return (await session.scalar(statement)) or 0


@dataclass(frozen=True)
class MonthlyReservation:
    """The period's count with the question just reserved, and whether its
    warnings were already claimed (plan, 8.6b)."""

    questions: int
    is_near_sent: bool
    is_reached_sent: bool


async def reserve_monthly_question(
    session: AsyncSession, business_id: UUID, period: Period, *, limit: int
) -> MonthlyReservation | None:
    """Counts one more question for the business if its period has room, or
    None at the limit. One statement, as for Test my bot."""
    statement = (
        insert(MonthlyQuestionCount)
        .values(
            business_id=business_id,
            period_start=period.start,
            period_end=period.end,
            questions=1,
        )
        .on_conflict_do_update(
            index_elements=[MonthlyQuestionCount.business_id, MonthlyQuestionCount.period_start],
            set_={"questions": MonthlyQuestionCount.questions + 1},
            where=(MonthlyQuestionCount.business_id == business_id)
            & (MonthlyQuestionCount.questions < limit),
        )
        .returning(
            MonthlyQuestionCount.questions,
            MonthlyQuestionCount.limit_80_notified_at,
            MonthlyQuestionCount.limit_100_notified_at,
        )
    )
    row = (await session.execute(statement)).one_or_none()
    if row is None:
        return None
    return MonthlyReservation(
        questions=row.questions,
        is_near_sent=row.limit_80_notified_at is not None,
        is_reached_sent=row.limit_100_notified_at is not None,
    )


async def claim_limit_warning(
    session: AsyncSession,
    business_id: UUID,
    period: Period,
    *,
    level: LimitLevel,
    limit: int,
    now: datetime,
) -> bool:
    """Marks the period's warning of `level` as sent, if the count still
    reaches it and nobody marked it before: only one claim ever wins, so the
    email goes at most once (plan, 8.6b)."""
    marker = (
        MonthlyQuestionCount.limit_100_notified_at
        if level == "reached"
        else MonthlyQuestionCount.limit_80_notified_at
    )
    statement = (
        update(MonthlyQuestionCount)
        .where(
            MonthlyQuestionCount.business_id == business_id,
            MonthlyQuestionCount.period_start == period.start,
            MonthlyQuestionCount.questions >= level_threshold(level, limit),
            marker.is_(None),
        )
        .values({marker: now})
        .returning(MonthlyQuestionCount.business_id)
    )
    return (await session.scalar(statement)) is not None


async def give_back_monthly_question(
    session: AsyncSession, business_id: UUID, period: Period
) -> None:
    await session.execute(
        update(MonthlyQuestionCount)
        .where(
            MonthlyQuestionCount.business_id == business_id,
            MonthlyQuestionCount.period_start == period.start,
            MonthlyQuestionCount.questions > 0,
        )
        .values(questions=MonthlyQuestionCount.questions - 1)
    )
