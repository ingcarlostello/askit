"""The recorder against a real Postgres, as askit_app with Row-Level Security:
how a refusal starts or joins a group (plan, 8.5a2), and what never gets in."""

import dataclasses
import logging
from uuid import UUID

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.chat.answering import DocumentsAnswer
from askit_api.conversations.constants import ConversationChannel
from askit_api.core.db import bind_business
from askit_api.uncovered.constants import LOCK_KEY_PREFIX
from askit_api.uncovered.service import UncoveredRecorder
from tests.retrieval.seed import vector
from tests.uncovered.seed import refusal, seed_refusals

pytestmark = pytest.mark.db

type Sessions = async_sessionmaker[AsyncSession]

FIRST = vector(1.0)
# 0.958 with FIRST: at or above the cut, so it joins FIRST's group.
CLOSE = vector(1.0, 0.3)
# 0.707 with FIRST: below the cut, so it starts a group of its own.
APART = vector(1.0, 1.0)
COUNTS = (
    "SELECT (SELECT count(*) FROM uncovered_groups), (SELECT count(*) FROM uncovered_questions)"
)


@pytest.fixture
def logs(
    caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> pytest.LogCaptureFixture:
    # Migrating the test database runs Alembic's fileConfig in this process,
    # which disables every logger that already exists, this one included.
    monkeypatch.setattr(logging.getLogger("askit_api.uncovered.service"), "disabled", False)
    caplog.set_level(logging.INFO)
    return caplog


async def record(
    sessions: Sessions,
    business_id: UUID,
    message_id: UUID,
    answer: DocumentsAnswer,
    channel: ConversationChannel = "link",
) -> None:
    async with sessions() as session:
        await bind_business(session, business_id)
        await UncoveredRecorder(session).record(business_id, message_id, answer, channel)


async def rows(db_engine: AsyncEngine, query: str, **params: object) -> list[tuple[object, ...]]:
    async with db_engine.connect() as connection:
        return [tuple(row) for row in await connection.execute(text(query), params)]


async def run(db_engine: AsyncEngine, statement: str, **params: object) -> None:
    async with db_engine.begin() as connection:
        await connection.execute(text(statement), params)


async def group_of(db_engine: AsyncEngine) -> dict[object, object]:
    """Each recorded message's group."""
    query = "SELECT message_id, group_id FROM uncovered_questions"
    return {message_id: group_id for message_id, group_id in await rows(db_engine, query)}


def answered(embedding: list[float]) -> DocumentsAnswer:
    """An answer with a source, with the question's vector its search computed."""
    return dataclasses.replace(refusal(embedding), answerable=True, refusal_reason=None)


async def groups(db_engine: AsyncEngine) -> list[tuple[object, ...]]:
    return await rows(
        db_engine, "SELECT status, resolved_by, hits_since_resolved FROM uncovered_groups"
    )


async def test_a_refusal_starts_an_open_group_with_its_question(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_refusals(connection, "user_owner_a", 1)
    [message_id] = seeded.message_ids

    await record(app_sessions, seeded.business_id, message_id, refusal(FIRST))

    assert await rows(
        db_engine,
        "SELECT business_id, detected_kind, status, owner_kind, resolved_by FROM uncovered_groups",
    ) == [(seeded.business_id, "not_documented", "open", None, None)]
    assert await rows(
        db_engine,
        "SELECT q.message_id, q.channel, q.language, q.refusal_reason, q.asked_at = m.created_at"
        " FROM uncovered_questions q JOIN messages m ON m.id = q.message_id",
    ) == [(message_id, "link", "es", "NOT_ANSWERABLE", True)]


async def test_a_close_question_joins_the_group_and_one_below_the_cut_starts_another(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_refusals(connection, "user_owner_a", 3)
    first, close, apart = seeded.message_ids

    for message_id, embedding in ((first, FIRST), (close, CLOSE), (apart, APART)):
        await record(app_sessions, seeded.business_id, message_id, refusal(embedding))

    groups = await group_of(db_engine)
    assert groups[first] == groups[close] != groups[apart]


async def test_a_question_joins_the_group_whose_first_question_is_nearest(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_refusals(connection, "user_owner_a", 3)
    parking, wifi, wifi_again = seeded.message_ids

    await record(app_sessions, seeded.business_id, parking, refusal(FIRST))
    await record(app_sessions, seeded.business_id, wifi, refusal(vector(0.0, 1.0)))
    # 0.981 with the second group's first question, 0.196 with the first's.
    await record(app_sessions, seeded.business_id, wifi_again, refusal(vector(0.2, 1.0)))

    groups = await group_of(db_engine)
    assert groups[wifi_again] == groups[wifi] != groups[parking]


async def test_a_not_documented_refusal_moves_an_off_topic_group(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_refusals(connection, "user_owner_a", 3)
    below_threshold, not_documented, off_topic = seeded.message_ids

    await record(
        app_sessions, seeded.business_id, below_threshold, refusal(FIRST, "BELOW_THRESHOLD")
    )
    assert await rows(db_engine, "SELECT detected_kind FROM uncovered_groups") == [("off_topic",)]
    await record(app_sessions, seeded.business_id, not_documented, refusal(CLOSE))
    await record(app_sessions, seeded.business_id, off_topic, refusal(CLOSE, "OFF_TOPIC"))

    assert await rows(db_engine, "SELECT detected_kind FROM uncovered_groups") == [
        ("not_documented",)
    ]


async def test_a_refusal_reopens_a_resolved_group_and_keeps_how_it_was_resolved(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_refusals(connection, "user_owner_a", 2)
    first, again = seeded.message_ids
    await record(app_sessions, seeded.business_id, first, refusal(FIRST))
    await run(
        db_engine,
        "UPDATE uncovered_groups SET status = 'resolved', resolved_by = 'covered',"
        " status_changed_at = '2026-11-01T00:00:00Z'",
    )

    await record(app_sessions, seeded.business_id, again, refusal(CLOSE))

    assert await rows(
        db_engine,
        "SELECT status, resolved_by, status_changed_at > '2026-11-01T00:00:00Z'"
        " FROM uncovered_groups",
    ) == [("open", "covered", True)]


async def test_a_dismissed_group_stays_dismissed_and_its_count_grows(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_refusals(connection, "user_owner_a", 2)
    first, again = seeded.message_ids
    await record(app_sessions, seeded.business_id, first, refusal(FIRST))
    await run(
        db_engine,
        "UPDATE uncovered_groups SET status = 'dismissed',"
        " status_changed_at = '2026-11-01T00:00:00Z'",
    )

    await record(app_sessions, seeded.business_id, again, refusal(CLOSE))

    assert await rows(
        db_engine,
        "SELECT status, status_changed_at = '2026-11-01T00:00:00Z',"
        " (SELECT count(*) FROM uncovered_questions) FROM uncovered_groups",
    ) == [("dismissed", True, 2)]


async def test_answers_and_test_chats_are_never_recorded(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_refusals(connection, "user_owner_a", 2)
    answered, tested = seeded.message_ids
    answer = dataclasses.replace(refusal(FIRST), answerable=True, refusal_reason=None)

    await record(app_sessions, seeded.business_id, answered, answer)
    await record(app_sessions, seeded.business_id, tested, refusal(FIRST), channel="test")

    assert await rows(db_engine, "SELECT count(*) FROM uncovered_groups") == [(0,)]
    assert await rows(db_engine, "SELECT count(*) FROM uncovered_questions") == [(0,)]


async def test_a_later_answer_resolves_the_open_group_it_s_near_then_adds_it_hits(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_refusals(connection, "user_owner_a", 3)
    refused, first_answer, second_answer = seeded.message_ids
    await record(app_sessions, seeded.business_id, refused, refusal(FIRST))

    await record(app_sessions, seeded.business_id, first_answer, answered(CLOSE))
    resolved = await groups(db_engine)
    await record(app_sessions, seeded.business_id, second_answer, answered(CLOSE), "widget")

    assert resolved == [("resolved", "answer", 0)]
    assert await groups(db_engine) == [("resolved", "answer", 1)]
    # Answers never become questions of a group.
    assert await rows(db_engine, COUNTS) == [(1, 1)]


async def test_an_answer_far_from_every_group_or_near_a_dismissed_one_changes_nothing(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_refusals(connection, "user_owner_a", 3)
    refused, far, near = seeded.message_ids
    await record(app_sessions, seeded.business_id, refused, refusal(FIRST))

    await record(app_sessions, seeded.business_id, far, answered(APART))
    still_open = await groups(db_engine)
    await run(db_engine, "UPDATE uncovered_groups SET status = 'dismissed'")
    await record(app_sessions, seeded.business_id, near, answered(CLOSE))

    assert still_open == [("open", None, 0)]
    assert await groups(db_engine) == [("dismissed", None, 0)]


async def test_demo_and_test_chat_answers_never_resolve_or_add_hits(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_refusals(connection, "user_owner_a", 3)
    refused, in_the_demo, in_a_test = seeded.message_ids
    await record(app_sessions, seeded.business_id, refused, refusal(FIRST))

    await record(app_sessions, seeded.business_id, in_the_demo, answered(FIRST), "demo")
    await record(app_sessions, seeded.business_id, in_a_test, answered(FIRST), "test")

    assert await groups(db_engine) == [("open", None, 0)]


async def test_an_answer_that_cant_get_the_lock_changes_nothing_and_never_raises(
    app_sessions: Sessions, db_engine: AsyncEngine, logs: pytest.LogCaptureFixture
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_refusals(connection, "user_owner_a", 2)
    refused, answer = seeded.message_ids
    await record(app_sessions, seeded.business_id, refused, refusal(FIRST))

    async with db_engine.connect() as holder:
        await holder.execute(
            text("SELECT pg_advisory_lock(hashtextextended(:key, 0))"),
            {"key": f"{LOCK_KEY_PREFIX}{seeded.business_id}"},
        )
        await record(app_sessions, seeded.business_id, answer, answered(CLOSE))
        await holder.execute(text("SELECT pg_advisory_unlock_all()"))

    assert await groups(db_engine) == [("open", None, 0)]
    assert "uncovered_record_failed" in logs.text


async def test_another_business_or_embedding_model_is_never_joined(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        business_a = await seed_refusals(connection, "user_owner_a", 2)
        business_b = await seed_refusals(connection, "user_owner_b", 1)
    other_model, same_question = business_a.message_ids
    await record(app_sessions, business_b.business_id, business_b.message_ids[0], refusal(FIRST))
    await record(
        app_sessions, business_a.business_id, other_model, refusal(FIRST, model="other-model")
    )

    await record(app_sessions, business_a.business_id, same_question, refusal(FIRST))

    assert await rows(
        db_engine,
        "SELECT g.business_id, g.embedding_model FROM uncovered_questions q"
        " JOIN uncovered_groups g ON g.id = q.group_id WHERE q.message_id = :id",
        id=same_question,
    ) == [(business_a.business_id, "fake-embeddings")]
    assert await rows(db_engine, "SELECT count(*) FROM uncovered_groups") == [(3,)]


async def test_a_message_is_recorded_once(
    app_sessions: Sessions, db_engine: AsyncEngine, logs: pytest.LogCaptureFixture
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_refusals(connection, "user_owner_a", 1)
    [message_id] = seeded.message_ids

    await record(app_sessions, seeded.business_id, message_id, refusal(FIRST))
    await record(app_sessions, seeded.business_id, message_id, refusal(FIRST))

    assert await rows(db_engine, "SELECT count(*) FROM uncovered_questions") == [(1,)]
    assert "uncovered_record_failed reason=IntegrityError" in logs.text


async def test_a_lock_held_too_long_leaves_the_question_out(
    app_sessions: Sessions, db_engine: AsyncEngine, logs: pytest.LogCaptureFixture
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_refusals(connection, "user_owner_a", 1)
    key = f"{LOCK_KEY_PREFIX}{seeded.business_id}"

    async with db_engine.connect() as holder:
        await holder.execute(
            text("SELECT pg_advisory_lock(hashtextextended(:key, 0))"), {"key": key}
        )
        # Waits the lock's timeout, then gives up without raising.
        await record(app_sessions, seeded.business_id, seeded.message_ids[0], refusal(FIRST))
        await holder.execute(text("SELECT pg_advisory_unlock_all()"))

    assert await rows(db_engine, "SELECT count(*) FROM uncovered_groups") == [(0,)]
    assert "uncovered_record_failed" in logs.text
    # Only a code: never the question.
    assert "parqueadero" not in logs.text


async def test_a_group_goes_with_its_last_message_and_leaves_no_vector(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_refusals(connection, "user_owner_a", 2)
    first, close = seeded.message_ids
    await record(app_sessions, seeded.business_id, first, refusal(FIRST))
    await record(app_sessions, seeded.business_id, close, refusal(CLOSE))

    await run(db_engine, "DELETE FROM messages WHERE id = :id", id=first)
    assert await rows(db_engine, COUNTS) == [(1, 1)]
    await run(db_engine, "DELETE FROM messages WHERE id = :id", id=close)

    assert await rows(db_engine, COUNTS) == [(0, 0)]
