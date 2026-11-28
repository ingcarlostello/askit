"""The public demo through the API: askit_app with Row-Level Security, fakes
for Voyage and DeepSeek. Anyone signed in asks the demo business, up to the
daily limit; refusals count, failures on Askit's side don't."""

import json
from datetime import UTC, datetime, timedelta
from typing import NoReturn
from uuid import UUID

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.conversations.service import ConversationsService
from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.demo.router import get_demo_rate_limiter
from askit_api.limits.dependencies import get_now
from askit_api.llm.base import LlmError
from tests.conftest import INTERNAL_SECRET, TEST_DEMO_QUESTIONS_PER_DAY, FakeEmbeddings, FakeLlm
from tests.conftest import bearer as session_of
from tests.retrieval.seed import QUESTION, Passage, seed_passages, vector
from tests.uncovered.seed import Asked, add_group

pytestmark = pytest.mark.db

ASK = {"business": "la-terraza", "question": "¿Tienen opciones vegetarianas?", "locale": "es"}
# 15:00 UTC: nine hours before the count starts again.
NOW = datetime(2026, 11, 12, 15, 0, tzinfo=UTC)
# Points away from every passage: no similarity reaches the threshold.
UNRELATED = vector(0.0, 0.0, 0.0, 1.0)


def visitor(user_id: str = "user_visitor", ip: str = "203.0.113.7") -> dict[str, str]:
    """A signed-in visitor's question, as the web server forwards it."""
    return {**session_of(user_id), "X-Internal-Secret": INTERNAL_SECRET, "X-Client-IP": ip}


def reply_citing_first_passage() -> str:
    return json.dumps(
        {
            "language": "es",
            "answerable": True,
            "off_topic": False,
            "answer": "Sí, risotto de hongos.",
            "citations": [{"passage": 1, "quote": "Risotto de hongos"}],
        }
    )


@pytest.fixture
def clock(app: FastAPI) -> dict[str, datetime]:
    """The time the limit counts by; a test moves it to cross a day."""
    current = {"now": NOW}
    app.dependency_overrides[get_now] = lambda: current["now"]
    return current


@pytest.fixture
async def terraza(db_engine: AsyncEngine, embeddings: FakeEmbeddings) -> UUID:
    """La Terraza, marked as a demo business, as the owner role would."""
    embeddings.query_vector = QUESTION
    async with db_engine.begin() as connection:
        seeded = await seed_passages(
            connection,
            "user_terraza_admin",
            [
                Passage("Risotto de hongos", vector(1.0)),
                Passage("Lasaña de berenjena", vector(0.0, 1.0)),
            ],
        )
        await connection.execute(
            text("UPDATE businesses SET demo_slug = 'la-terraza' WHERE id = :id"),
            {"id": seeded.business_id},
        )
    return seeded.business_id


async def stored(db_engine: AsyncEngine, query: str) -> list[tuple[object, ...]]:
    async with db_engine.connect() as connection:
        return [tuple(row) for row in await connection.execute(text(query))]


@pytest.mark.usefixtures("terraza", "clock")
async def test_lists_the_demo_businesses_and_the_questions_left(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        await seed_passages(connection, "user_owner_fogon", [Passage("Menú", vector(1.0))])

    response = await client.get("/demo", headers=session_of("user_visitor"))

    assert response.status_code == 200
    assert response.json() == {
        "businesses": [{"slug": "la-terraza"}],
        "quota": {
            "questions_per_day": TEST_DEMO_QUESTIONS_PER_DAY,
            "questions_left": TEST_DEMO_QUESTIONS_PER_DAY,
            "resets_at": "2026-11-13T00:00:00Z",
        },
    }


async def test_the_demo_needs_a_session(client: AsyncClient) -> None:
    assert (await client.get("/demo")).status_code == 401


@pytest.mark.usefixtures("terraza", "clock")
async def test_a_question_needs_the_internal_secret(client: AsyncClient) -> None:
    response = await client.post("/chat/demo", json=ASK, headers=session_of("user_visitor"))

    assert response.status_code == 401


@pytest.mark.usefixtures("clock")
async def test_answers_from_the_demo_business_into_the_demo_channel(
    client: AsyncClient, terraza: UUID, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [reply_citing_first_passage()]

    response = await client.post("/chat/demo", json=ASK, headers=visitor())

    assert response.status_code == 200
    body = response.json()
    assert (body["answerable"], body["answer"]) == (True, "Sí, risotto de hongos.")
    assert [passage["cited"] for passage in body["passages"]] == [True, False]
    # The visitor sees no relevance or cost (design 2c).
    assert "relevance" not in body["passages"][0]
    assert "usage" not in body
    assert body["quota"]["questions_left"] == TEST_DEMO_QUESTIONS_PER_DAY - 1
    assert await stored(db_engine, "SELECT business_id, channel FROM conversations") == [
        (terraza, "demo")
    ]
    assert await stored(db_engine, "SELECT question FROM messages") == [(ASK["question"],)]


@pytest.mark.usefixtures("terraza", "clock")
async def test_the_next_question_continues_the_same_chat(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [reply_citing_first_passage(), reply_citing_first_passage()]

    first = (await client.post("/chat/demo", json=ASK, headers=visitor())).json()
    again = {**ASK, "conversation_id": first["conversation_id"]}
    second = (await client.post("/chat/demo", json=again, headers=visitor())).json()

    assert second["conversation_id"] == first["conversation_id"]
    assert await stored(db_engine, "SELECT count(*) FROM messages") == [(2,)]


@pytest.mark.usefixtures("terraza", "clock")
async def test_the_question_after_the_last_one_waits_for_the_next_day(
    client: AsyncClient, llm: FakeLlm, clock: dict[str, datetime]
) -> None:
    llm.with_documents_replies = [reply_citing_first_passage()] * (TEST_DEMO_QUESTIONS_PER_DAY + 1)
    # Different questions: the same one three times in a row is spam.
    for n in range(TEST_DEMO_QUESTIONS_PER_DAY):
        question = {**ASK, "question": f"Pregunta {n}"}
        assert (
            await client.post("/chat/demo", json=question, headers=visitor())
        ).status_code == 200

    blocked = await client.post("/chat/demo", json=ASK, headers=visitor())

    assert blocked.status_code == 429
    assert blocked.json()["error"] == {
        "code": "DEMO_LIMIT_REACHED",
        "params": {
            "questions_per_day": TEST_DEMO_QUESTIONS_PER_DAY,
            "resets_at": "2026-11-13T00:00:00Z",
        },
    }
    assert blocked.headers["Retry-After"] == str(9 * 3600)
    assert len(llm.calls) == TEST_DEMO_QUESTIONS_PER_DAY
    # Another account still has its own questions.
    other = await client.post("/chat/demo", json=ASK, headers=visitor("user_other"))
    assert other.status_code == 200

    clock["now"] = datetime(2026, 11, 13, 0, 0, 1, tzinfo=UTC)
    llm.with_documents_replies = [reply_citing_first_passage()]
    assert (await client.post("/chat/demo", json=ASK, headers=visitor())).status_code == 200


@pytest.mark.usefixtures("terraza", "clock")
async def test_the_third_identical_question_is_blocked_not_stored_and_not_counted(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [reply_citing_first_passage()] * 2
    for _ in range(2):
        assert (await client.post("/chat/demo", json=ASK, headers=visitor())).status_code == 200

    blocked = await client.post("/chat/demo", json=ASK, headers=visitor())

    assert blocked.status_code == 429
    # SPAM_BLOCK_MINUTES (60 in the tests) after the question that broke the rule.
    assert blocked.json()["error"] == {
        "code": "SPAM_BLOCKED",
        "params": {"blocked_until": "2026-11-12T16:00:00Z"},
    }
    assert blocked.headers["Retry-After"] == "3600"
    assert len(llm.calls) == 2
    assert await stored(db_engine, "SELECT count(*) FROM messages") == [(2,)]
    overview = (await client.get("/demo", headers=session_of("user_visitor"))).json()
    assert overview["quota"]["questions_left"] == TEST_DEMO_QUESTIONS_PER_DAY - 2


@pytest.mark.usefixtures("terraza", "clock")
async def test_a_spam_blocked_question_never_reaches_the_ip_backup(
    app: FastAPI, client: AsyncClient, llm: FakeLlm
) -> None:
    # The backup lets this IP ask twice an hour: the third question has to be
    # turned away as spam before it can spend the backup.
    limiter = SlidingWindowRateLimiter(2, timedelta(hours=1))
    app.dependency_overrides[get_demo_rate_limiter] = lambda: limiter
    llm.with_documents_replies = [reply_citing_first_passage()] * 2
    for _ in range(2):
        await client.post("/chat/demo", json=ASK, headers=visitor())

    blocked = await client.post("/chat/demo", json=ASK, headers=visitor())

    assert blocked.json()["error"]["code"] == "SPAM_BLOCKED"


@pytest.mark.usefixtures("terraza", "clock")
async def test_asking_again_after_failures_on_askits_side_isnt_spam(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.error = LlmError("status 500")
    for _ in range(2):
        assert (await client.post("/chat/demo", json=ASK, headers=visitor())).status_code == 500
    llm.error = None
    llm.with_documents_replies = [reply_citing_first_passage()]

    third = await client.post("/chat/demo", json=ASK, headers=visitor())

    assert third.status_code == 200


@pytest.mark.usefixtures("terraza", "clock")
async def test_a_refusal_counts_like_an_answer(
    client: AsyncClient, embeddings: FakeEmbeddings, llm: FakeLlm
) -> None:
    embeddings.query_vector = UNRELATED

    body = (await client.post("/chat/demo", json=ASK, headers=visitor())).json()

    assert (body["answerable"], body["refusal_kind"]) == (False, "off_topic")
    assert body["quota"]["questions_left"] == TEST_DEMO_QUESTIONS_PER_DAY - 1
    assert llm.calls == []


@pytest.mark.usefixtures("clock")
async def test_a_demo_refusal_feeds_the_demo_business_lists(
    client: AsyncClient, embeddings: FakeEmbeddings, terraza: UUID, db_engine: AsyncEngine
) -> None:
    embeddings.query_vector = UNRELATED

    await client.post("/chat/demo", json=ASK, headers=visitor())

    assert await stored(
        db_engine,
        "SELECT g.business_id, q.channel FROM uncovered_questions q"
        " JOIN uncovered_groups g ON g.id = q.group_id",
    ) == [(terraza, "demo")]


@pytest.mark.usefixtures("clock")
async def test_a_demo_answer_never_resolves_a_group_or_adds_it_a_hit(
    client: AsyncClient, llm: FakeLlm, terraza: UUID, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        # Near the question: a link or a widget answer would resolve it.
        await add_group(
            connection,
            terraza,
            [Asked("¿Tienen platos vegetarianos?", NOW - timedelta(days=1), channel="demo")],
        )
    llm.with_documents_replies = [reply_citing_first_passage()]

    body = (await client.post("/chat/demo", json=ASK, headers=visitor())).json()

    assert body["answerable"] is True
    assert await stored(
        db_engine, "SELECT status, resolved_by, hits_since_resolved FROM uncovered_groups"
    ) == [("open", None, 0)]


@pytest.mark.usefixtures("terraza", "clock")
async def test_the_off_topic_refusal_names_the_demo_business_once_its_admin_does(
    client: AsyncClient, embeddings: FakeEmbeddings
) -> None:
    embeddings.query_vector = UNRELATED
    before = (await client.post("/chat/demo", json=ASK, headers=visitor())).json()
    await client.put(
        "/assistant",
        json={"name": "La Terraza", "greeting_en": None, "greeting_es": None, "contact": None},
        headers=session_of("user_terraza_admin"),
    )

    after = (await client.post("/chat/demo", json=ASK, headers=visitor())).json()

    assert before["answer"] == (
        "Solo puedo responder con la información de este negocio, y eso no aparece en ella."
    )
    assert after["answer"] == (
        "Solo puedo responder con la información de La Terraza, y eso no aparece en ella."
    )


@pytest.mark.usefixtures("terraza", "clock")
async def test_a_failure_on_askits_side_gives_the_question_back(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.error = LlmError("status 500")

    response = await client.post("/chat/demo", json=ASK, headers=visitor())

    assert response.status_code == 500
    overview = (await client.get("/demo", headers=session_of("user_visitor"))).json()
    assert overview["quota"]["questions_left"] == TEST_DEMO_QUESTIONS_PER_DAY
    assert await stored(db_engine, "SELECT count(*) FROM messages") == [(0,)]


@pytest.mark.usefixtures("terraza", "clock")
async def test_an_answer_past_the_time_cap_gives_the_question_back(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The web stops waiting at 60 s and tells the visitor the question didn't
    # count: the API gives up first, so that's true.
    monkeypatch.setattr("askit_api.demo.service.ANSWER_TIME_CAP_SECONDS", 0.01)
    llm.delay_seconds = 1
    llm.with_documents_replies = [reply_citing_first_passage()]

    response = await client.post("/chat/demo", json=ASK, headers=visitor())

    assert response.status_code == 500
    overview = (await client.get("/demo", headers=session_of("user_visitor"))).json()
    assert overview["quota"]["questions_left"] == TEST_DEMO_QUESTIONS_PER_DAY
    assert await stored(db_engine, "SELECT count(*) FROM messages") == [(0,)]


@pytest.mark.usefixtures("terraza", "clock")
async def test_a_failure_storing_the_answer_gives_the_question_back(
    client: AsyncClient, llm: FakeLlm, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def fail(*_args: object, **_kwargs: object) -> NoReturn:
        raise RuntimeError("the database went away")

    monkeypatch.setattr(ConversationsService, "record_message", fail)
    llm.with_documents_replies = [reply_citing_first_passage()]

    response = await client.post("/chat/demo", json=ASK, headers=visitor())

    assert response.status_code == 500
    overview = (await client.get("/demo", headers=session_of("user_visitor"))).json()
    assert overview["quota"]["questions_left"] == TEST_DEMO_QUESTIONS_PER_DAY


@pytest.mark.usefixtures("terraza", "clock")
async def test_a_business_that_isnt_a_demo_cant_be_asked(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        await seed_passages(connection, "user_owner_fogon", [Passage("Menú", vector(1.0))])

    response = await client.post(
        "/chat/demo", json={**ASK, "business": "el-fogon"}, headers=visitor()
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "DEMO_BUSINESS_NOT_FOUND"
    assert await stored(db_engine, "SELECT count(*) FROM demo_question_counts") == [(0,)]


@pytest.mark.usefixtures("clock")
async def test_the_demo_answers_only_from_its_own_passages(
    client: AsyncClient, terraza: UUID, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        # The question's own direction: a search that crossed businesses would find it first.
        await seed_passages(connection, "user_owner_fogon", [Passage("Menú de El Fogón", QUESTION)])
    llm.with_documents_replies = [reply_citing_first_passage()]

    body = (await client.post("/chat/demo", json=ASK, headers=visitor())).json()

    assert "Menú de El Fogón" not in [passage["content"] for passage in body["passages"]]
    [(_, prompt)] = llm.calls
    assert "El Fogón" not in prompt


@pytest.mark.usefixtures("clock")
async def test_a_test_chat_cant_be_continued_from_the_demo(
    client: AsyncClient, terraza: UUID, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        test_chat = await connection.scalar(
            text(
                "INSERT INTO conversations (business_id, channel) VALUES (:id, 'test') RETURNING id"
            ),
            {"id": terraza},
        )

    response = await client.post(
        "/chat/demo", json={**ASK, "conversation_id": str(test_chat)}, headers=visitor()
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "CONVERSATION_NOT_FOUND"
    assert await stored(db_engine, "SELECT count(*) FROM demo_question_counts") == [(0,)]


@pytest.mark.usefixtures("terraza", "clock")
async def test_the_ip_backup_stops_many_accounts_behind_one_ip(
    app: FastAPI, client: AsyncClient, llm: FakeLlm
) -> None:
    limiter = SlidingWindowRateLimiter(2, timedelta(hours=1))
    app.dependency_overrides[get_demo_rate_limiter] = lambda: limiter
    llm.with_documents_replies = [reply_citing_first_passage()] * 3

    for user in ("user_a", "user_b"):
        assert (await client.post("/chat/demo", json=ASK, headers=visitor(user))).status_code == 200
    blocked = await client.post("/chat/demo", json=ASK, headers=visitor("user_c"))
    elsewhere = await client.post(
        "/chat/demo", json=ASK, headers=visitor("user_c", ip="198.51.100.4")
    )

    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "RATE_LIMITED"
    assert elsewhere.status_code == 200


@pytest.mark.usefixtures("terraza", "clock")
async def test_the_demo_questions_show_in_the_demo_channel_of_its_conversations(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [reply_citing_first_passage()]
    await client.post("/chat/demo", json=ASK, headers=visitor())

    owner = session_of("user_terraza_admin")
    demo_chats = (await client.get("/conversations?channel=demo", headers=owner)).json()
    test_chats = (await client.get("/conversations?channel=test", headers=owner)).json()

    assert [chat["channel"] for chat in demo_chats["conversations"]] == ["demo"]
    assert test_chats["conversations"] == []
