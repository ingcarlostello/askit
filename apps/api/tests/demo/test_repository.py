"""The daily count, as askit_app: two questions at once never both take the
last place."""

import asyncio
from datetime import date

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.demo import repository

pytestmark = pytest.mark.db

DAY = date(2026, 11, 12)
PER_DAY = 3


async def counted(db_engine: AsyncEngine, user_id: str) -> int:
    async with db_engine.connect() as connection:
        value = await connection.scalar(
            text("SELECT questions FROM demo_question_counts WHERE user_id = :user"),
            {"user": user_id},
        )
    return int(value or 0)


async def reserve(sessions: async_sessionmaker[AsyncSession], user_id: str) -> int | None:
    async with sessions() as session:
        used = await repository.reserve_question(session, user_id, DAY, PER_DAY)
        await session.commit()
        return used


async def test_reserving_counts_up_to_the_limit_and_then_refuses(
    app_sessions: async_sessionmaker[AsyncSession], db_engine: AsyncEngine
) -> None:
    results = [await reserve(app_sessions, "user_visitor") for _ in range(PER_DAY + 1)]

    assert results == [1, 2, 3, None]
    assert await counted(db_engine, "user_visitor") == PER_DAY


async def test_two_questions_at_once_cant_both_take_the_last_place(
    app_sessions: async_sessionmaker[AsyncSession], db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        await connection.execute(
            text("INSERT INTO demo_question_counts VALUES ('user_visitor', :day, :used)"),
            {"day": DAY, "used": PER_DAY - 1},
        )

    results = await asyncio.gather(
        reserve(app_sessions, "user_visitor"), reserve(app_sessions, "user_visitor")
    )

    assert sorted(results, key=lambda used: used or 0) == [None, PER_DAY]
    assert await counted(db_engine, "user_visitor") == PER_DAY


async def test_giving_back_never_goes_below_zero(
    app_sessions: async_sessionmaker[AsyncSession], db_engine: AsyncEngine
) -> None:
    await reserve(app_sessions, "user_visitor")

    for _ in range(2):
        async with app_sessions() as session:
            await repository.give_back_question(session, "user_visitor", DAY)
            await session.commit()

    assert await counted(db_engine, "user_visitor") == 0
