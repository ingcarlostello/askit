"""The backfill of the refusals asked before 8.5 (plan, 8.5a3), as askit_app
with Row-Level Security and a fake for Voyage: a dry run only counts, a real
one groups them like the recorder, and it can run again."""

from uuid import UUID

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.core.db import bind_business
from askit_api.uncovered.backfill import BackfillCounts, backfill
from askit_api.uncovered.constants import LOCK_KEY_PREFIX
from askit_api.uncovered.service import UncoveredRecorder
from tests.conftest import FakeEmbeddings
from tests.retrieval.seed import vector
from tests.uncovered.seed import add_business, add_chat, refusal

pytestmark = pytest.mark.db

type Sessions = async_sessionmaker[AsyncSession]

PARKING = "¿Tienen parqueadero?"
PARKING_NEARBY = "¿Hay parqueadero cerca?"
NEQUI = "¿Aceptan Nequi?"


async def rows(db_engine: AsyncEngine, query: str) -> list[tuple[object, ...]]:
    async with db_engine.connect() as connection:
        return [tuple(row) for row in await connection.execute(text(query))]


@pytest.fixture
def vectors(embeddings: FakeEmbeddings) -> FakeEmbeddings:
    # The two parking questions are close (0.958); Nequi is far from both.
    embeddings.vectors = {
        PARKING: vector(1.0),
        PARKING_NEARBY: vector(1.0, 0.3),
        NEQUI: vector(0.0, 1.0),
    }
    return embeddings


@pytest.fixture
async def past(app_sessions: Sessions, db_engine: AsyncEngine) -> dict[str, UUID]:
    """La Esquina: two link refusals to record, one already recorded, an
    answer and a Test my bot refusal. El Fogón: one demo refusal."""
    async with db_engine.begin() as connection:
        esquina = await add_business(connection, "user_owner_a")
        fogon = await add_business(connection, "user_owner_b")
        recorded, parking, nearby = await add_chat(
            connection, esquina, ["¿Abren los lunes?", PARKING, PARKING_NEARBY]
        )
        await add_chat(connection, esquina, ["¿Tienen menú?"], answerable=True)
        await add_chat(connection, esquina, ["¿Tienen wifi?"], channel="test")
        [nequi] = await add_chat(connection, fogon, [NEQUI], channel="demo")
    async with app_sessions() as session:
        await bind_business(session, esquina)
        await UncoveredRecorder(session).record(
            esquina, recorded, refusal(vector(0.0, 0.0, 1.0)), "link"
        )
    return {
        "esquina": esquina,
        "fogon": fogon,
        "parking": parking,
        "nearby": nearby,
        "nequi": nequi,
    }


@pytest.mark.usefixtures("past")
async def test_a_dry_run_only_counts(
    app_sessions: Sessions, vectors: FakeEmbeddings, db_engine: AsyncEngine
) -> None:
    counts = await backfill(app_sessions, vectors, dry_run=True)

    assert counts == BackfillCounts(businesses=2, refusals=3)
    assert vectors.queries == []
    assert await rows(db_engine, "SELECT count(*) FROM uncovered_questions") == [(1,)]


async def test_records_past_refusals_in_their_groups_and_can_run_again(
    app_sessions: Sessions,
    vectors: FakeEmbeddings,
    db_engine: AsyncEngine,
    past: dict[str, UUID],
) -> None:
    first = await backfill(app_sessions, vectors, dry_run=False)
    again = await backfill(app_sessions, vectors, dry_run=False)

    assert first == BackfillCounts(businesses=2, refusals=3, recorded=3, new_groups=2)
    assert again == BackfillCounts()
    groups = dict(
        (message_id, group_id)
        for message_id, group_id in await rows(
            db_engine, "SELECT message_id, group_id FROM uncovered_questions"
        )
    )
    assert groups[past["parking"]] == groups[past["nearby"]] != groups[past["nequi"]]
    # Each keeps its channel and the time it was asked.
    assert await rows(
        db_engine,
        "SELECT q.channel, bool_and(q.asked_at = m.created_at) FROM uncovered_questions q"
        " JOIN messages m ON m.id = q.message_id GROUP BY q.channel ORDER BY q.channel",
    ) == [("demo", True), ("link", True)]


async def test_a_refusal_that_fails_is_counted_and_left_for_the_next_run(
    app_sessions: Sessions,
    vectors: FakeEmbeddings,
    db_engine: AsyncEngine,
    past: dict[str, UUID],
) -> None:
    async with db_engine.connect() as holder:
        await holder.execute(
            text("SELECT pg_advisory_lock(hashtextextended(:key, 0))"),
            {"key": f"{LOCK_KEY_PREFIX}{past['esquina']}"},
        )
        # La Esquina's two wait for the lock and give up; El Fogón's goes in.
        blocked = await backfill(app_sessions, vectors, dry_run=False)
        await holder.execute(text("SELECT pg_advisory_unlock_all()"))
    after = await backfill(app_sessions, vectors, dry_run=False)

    assert blocked == BackfillCounts(businesses=2, refusals=3, recorded=1, new_groups=1, failed=2)
    assert after == BackfillCounts(businesses=1, refusals=2, recorded=2, new_groups=1)
