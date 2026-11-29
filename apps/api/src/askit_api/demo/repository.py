from datetime import date

from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.demo.models import DemoQuestionCount


async def count_questions(session: AsyncSession, user_id: str, day: date) -> int:
    statement = select(DemoQuestionCount.questions).where(
        DemoQuestionCount.user_id == user_id, DemoQuestionCount.day == day
    )
    return (await session.scalar(statement)) or 0


async def reserve_question(
    session: AsyncSession, user_id: str, day: date, per_day: int
) -> int | None:
    """Counts one more question for the account if it has any left that day:
    the new count, or None at the limit. One statement, so two questions at
    once can't both take the last place: the second waits for the first's row
    and sees it full."""
    statement = (
        insert(DemoQuestionCount)
        .values(user_id=user_id, day=day, questions=1)
        .on_conflict_do_update(
            index_elements=[DemoQuestionCount.user_id, DemoQuestionCount.day],
            set_={"questions": DemoQuestionCount.questions + 1},
            where=DemoQuestionCount.questions < per_day,
        )
        .returning(DemoQuestionCount.questions)
    )
    return await session.scalar(statement)


async def list_counts(session: AsyncSession, user_id: str) -> list[DemoQuestionCount]:
    """The account's questions to the demo, per day, the oldest first."""
    statement = (
        select(DemoQuestionCount)
        .where(DemoQuestionCount.user_id == user_id)
        .order_by(DemoQuestionCount.day)
    )
    return list((await session.scalars(statement)).all())


async def delete_counts(session: AsyncSession, user_id: str) -> None:
    """An account's daily counts, deleted with the account (plan, 8.4d). As
    the owner role, and as the app role from Account (migration 0015)."""
    await session.execute(delete(DemoQuestionCount).where(DemoQuestionCount.user_id == user_id))


async def give_back_question(session: AsyncSession, user_id: str, day: date) -> None:
    await session.execute(
        update(DemoQuestionCount)
        .where(
            DemoQuestionCount.user_id == user_id,
            DemoQuestionCount.day == day,
            DemoQuestionCount.questions > 0,
        )
        .values(questions=DemoQuestionCount.questions - 1)
    )
