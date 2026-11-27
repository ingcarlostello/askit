"""Row-Level Security and the keys on uncovered groups and questions, each on
its own: the queries here are deliberately unfiltered, so only the policies
keep businesses apart (rules, 16)."""

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.core.db import bind_business
from askit_api.uncovered.models import UncoveredGroup, UncoveredQuestion
from askit_api.uncovered.service import UncoveredRecorder
from tests.retrieval.seed import vector
from tests.uncovered.seed import SeededRefusals, refusal, seed_refusals

pytestmark = pytest.mark.db

type Sessions = async_sessionmaker[AsyncSession]
type Pair = tuple[SeededRefusals, SeededRefusals]


@pytest.fixture
async def two_recorded(app_sessions: Sessions, db_engine: AsyncEngine) -> Pair:
    """Two businesses, each with one refusal recorded in a group of its own."""
    async with db_engine.begin() as connection:
        business_a = await seed_refusals(connection, "user_owner_a", 1)
        business_b = await seed_refusals(connection, "user_owner_b", 1)
    for seeded in (business_a, business_b):
        async with app_sessions() as session:
            await bind_business(session, seeded.business_id)
            await UncoveredRecorder(session).record(
                seeded.business_id, seeded.message_ids[0], refusal(vector(1.0)), "link"
            )
    return business_a, business_b


async def test_a_bound_session_sees_only_its_business_groups_and_questions(
    app_sessions: Sessions, two_recorded: Pair
) -> None:
    business_a, _ = two_recorded

    async with app_sessions() as session:
        await bind_business(session, business_a.business_id)
        groups = set((await session.scalars(select(UncoveredGroup.business_id))).all())
        questions = set((await session.scalars(select(UncoveredQuestion.message_id))).all())

    assert groups == {business_a.business_id}
    assert questions == set(business_a.message_ids)


async def test_an_unbound_session_sees_no_group(app_sessions: Sessions, two_recorded: Pair) -> None:
    async with app_sessions() as session:
        groups = (await session.scalars(select(UncoveredGroup.id))).all()
        questions = (await session.scalars(select(UncoveredQuestion.id))).all()

    assert groups == questions == []


async def test_a_bound_session_cannot_start_a_group_for_another_business(
    app_sessions: Sessions, two_recorded: Pair
) -> None:
    business_a, business_b = two_recorded

    async with app_sessions() as session:
        await bind_business(session, business_a.business_id)
        session.add(
            UncoveredGroup(
                business_id=business_b.business_id,
                embedding=vector(1.0),
                embedding_model="fake-embeddings",
                detected_kind="off_topic",
            )
        )
        with pytest.raises(DBAPIError, match="row-level security"):
            await session.flush()


@pytest.mark.parametrize("table", ["uncovered_groups", "uncovered_questions"])
async def test_the_app_role_deletes_no_group_and_no_question(
    app_sessions: Sessions, two_recorded: Pair, table: str
) -> None:
    """A group goes only with its last question, and a question with its message."""
    business_a, _ = two_recorded

    async with app_sessions() as session:
        await bind_business(session, business_a.business_id)
        with pytest.raises(DBAPIError, match="permission denied"):
            await session.execute(text(f"DELETE FROM {table}"))


async def test_a_question_cannot_point_at_another_business_message(
    db_engine: AsyncEngine, two_recorded: Pair
) -> None:
    business_a, business_b = two_recorded
    async with db_engine.connect() as connection:
        group_a = await connection.scalar(
            text("SELECT id FROM uncovered_groups WHERE business_id = :id"),
            {"id": business_a.business_id},
        )

    with pytest.raises(IntegrityError):
        async with db_engine.begin() as connection:
            await connection.execute(
                text(
                    "INSERT INTO uncovered_questions (business_id, group_id, message_id, channel,"
                    " language, refusal_reason, asked_at) VALUES (:business_id, :group_id,"
                    " :message_id, 'link', 'es', 'NOT_ANSWERABLE', now())"
                ),
                {
                    "business_id": business_a.business_id,
                    "group_id": group_a,
                    "message_id": business_b.message_ids[0],
                },
            )
