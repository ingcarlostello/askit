"""Row-Level Security on suggested_questions, tested on its own: the queries
here are deliberately unfiltered, so only the policy keeps businesses apart
(rules, 16)."""

from dataclasses import dataclass
from uuid import UUID

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.core.db import bind_business
from askit_api.suggestions.models import SuggestedQuestions
from tests.suggestions.seed import seed_business, seed_suggestions

pytestmark = pytest.mark.db

type Sessions = async_sessionmaker[AsyncSession]


@dataclass(frozen=True)
class Seeded:
    business_id: UUID
    suggestions_id: UUID


@pytest.fixture
async def two_businesses(db_engine: AsyncEngine) -> tuple[Seeded, Seeded]:
    seeded: list[Seeded] = []
    async with db_engine.begin() as connection:
        for owner in ("user_owner_a", "user_owner_b"):
            business_id = await seed_business(connection, owner)
            seeded.append(Seeded(business_id, await seed_suggestions(connection, business_id)))
    return seeded[0], seeded[1]


async def test_a_bound_session_sees_only_its_business_suggestions(
    app_sessions: Sessions, two_businesses: tuple[Seeded, Seeded]
) -> None:
    business_a, _ = two_businesses

    async with app_sessions() as session:
        await bind_business(session, business_a.business_id)
        found = (await session.scalars(select(SuggestedQuestions.id))).all()

    assert found == [business_a.suggestions_id]


async def test_an_unbound_session_sees_no_suggestions(
    app_sessions: Sessions, two_businesses: tuple[Seeded, Seeded]
) -> None:
    async with app_sessions() as session:
        found = (await session.scalars(select(SuggestedQuestions.id))).all()

    assert found == []


async def test_a_bound_session_cannot_write_suggestions_for_another_business(
    app_sessions: Sessions, two_businesses: tuple[Seeded, Seeded]
) -> None:
    business_a, business_b = two_businesses

    async with app_sessions() as session:
        await bind_business(session, business_a.business_id)
        session.add(
            SuggestedQuestions(
                business_id=business_b.business_id,
                passages_fingerprint="0" * 32,
                questions=[],
                model="deepseek-flash",
                prompt_version="suggested_questions.v1",
                llm_calls=1,
                input_tokens=0,
                cached_input_tokens=0,
                output_tokens=0,
                cost_micro_usd=0,
                latency_ms=0,
            )
        )
        with pytest.raises(DBAPIError, match="row-level security"):
            await session.flush()


async def test_the_app_role_cannot_change_or_delete_suggestions(
    app_sessions: Sessions, two_businesses: tuple[Seeded, Seeded]
) -> None:
    """Each set is the record of the call that wrote it: written once."""
    business_a, _ = two_businesses

    for statement in (
        "UPDATE suggested_questions SET llm_calls = 2",
        "DELETE FROM suggested_questions",
    ):
        async with app_sessions() as session:
            await bind_business(session, business_a.business_id)
            with pytest.raises(DBAPIError, match="permission denied"):
                await session.execute(text(statement))
