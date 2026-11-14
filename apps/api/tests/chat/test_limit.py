"""Test my bot's daily limit through the API (plan, 10.3): every question
counts, refusals included and a side-by-side one once; failures on Askit's
side are given back. askit_app with Row-Level Security, fakes for Voyage and
DeepSeek."""

import json
from datetime import UTC, datetime
from typing import NoReturn
from uuid import UUID

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.conversations.service import ConversationsService
from askit_api.limits.dependencies import get_now
from askit_api.llm.base import LlmError
from tests.conftest import TEST_BOT_QUESTIONS_PER_DAY, FakeEmbeddings, FakeLlm, bearer
from tests.retrieval.seed import QUESTION, Passage, seed_passages, vector

pytestmark = pytest.mark.db

ASK = {"question": "¿Tienen opciones vegetarianas?", "locale": "es"}
SIDE_BY_SIDE = ASK | {"mode": "side_by_side"}
# 15:00 UTC: nine hours before the count starts again.
NOW = datetime(2026, 11, 14, 15, 0, tzinfo=UTC)
# Points away from every passage: no similarity reaches the threshold.
UNRELATED = vector(0.0, 0.0, 0.0, 1.0)
ANSWER = json.dumps(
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
    """The signed-in owner's business, with passages at known distances."""
    embeddings.query_vector = QUESTION
    async with db_engine.begin() as connection:
        seeded = await seed_passages(
            connection, "user_owner_a", [Passage("Risotto de hongos", vector(1.0))]
        )
    return seeded.business_id


async def questions_left(client: AsyncClient, owner: str = "user_owner_a") -> int:
    quota = (await client.get("/chat/test/quota", headers=bearer(owner))).json()
    left: int = quota["questions_left"]
    return left


@pytest.mark.usefixtures("terraza")
async def test_the_question_after_the_last_one_waits_for_the_next_day(
    client: AsyncClient, llm: FakeLlm, clock: dict[str, datetime]
) -> None:
    llm.with_documents_replies = [ANSWER] * TEST_BOT_QUESTIONS_PER_DAY
    for _ in range(TEST_BOT_QUESTIONS_PER_DAY):
        assert (await client.post("/chat/test", json=ASK, headers=bearer())).status_code == 200
    calls = len(llm.calls)

    blocked = await client.post("/chat/test", json=ASK, headers=bearer())
    blocked_side_by_side = await client.post("/chat/test", json=SIDE_BY_SIDE, headers=bearer())

    assert blocked.status_code == blocked_side_by_side.status_code == 429
    assert blocked.json()["error"] == {
        "code": "TEST_LIMIT_REACHED",
        "params": {
            "questions_per_day": TEST_BOT_QUESTIONS_PER_DAY,
            "resets_at": "2026-11-15T00:00:00Z",
        },
    }
    assert blocked.headers["Retry-After"] == str(9 * 3600)
    # Turned away before the model, in either mode.
    assert len(llm.calls) == calls

    clock["now"] = datetime(2026, 11, 15, 0, 0, 1, tzinfo=UTC)
    llm.with_documents_replies = [ANSWER]
    assert (await client.post("/chat/test", json=ASK, headers=bearer())).status_code == 200


@pytest.mark.usefixtures("terraza", "clock")
async def test_each_answer_says_what_is_left_and_a_side_by_side_question_counts_once(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [ANSWER, ANSWER]
    llm.without_documents_replies = ['{"answer": "Sí, pizza margarita."}']

    first = (await client.post("/chat/test", json=ASK, headers=bearer())).json()
    second = (await client.post("/chat/test", json=SIDE_BY_SIDE, headers=bearer())).json()

    assert first["quota"] == {
        "questions_per_day": TEST_BOT_QUESTIONS_PER_DAY,
        "questions_left": TEST_BOT_QUESTIONS_PER_DAY - 1,
        "resets_at": "2026-11-15T00:00:00Z",
    }
    assert second["quota"]["questions_left"] == TEST_BOT_QUESTIONS_PER_DAY - 2
    assert await questions_left(client) == TEST_BOT_QUESTIONS_PER_DAY - 2


@pytest.mark.usefixtures("terraza", "clock")
async def test_a_refusal_counts_like_an_answer(
    client: AsyncClient, llm: FakeLlm, embeddings: FakeEmbeddings
) -> None:
    embeddings.query_vector = UNRELATED

    body = (await client.post("/chat/test", json=ASK, headers=bearer())).json()

    assert body["answerable"] is False
    assert body["quota"]["questions_left"] == TEST_BOT_QUESTIONS_PER_DAY - 1
    assert llm.calls == []


@pytest.mark.usefixtures("terraza", "clock")
async def test_each_business_has_its_own_questions(
    client: AsyncClient, llm: FakeLlm, embeddings: FakeEmbeddings
) -> None:
    embeddings.query_vector = UNRELATED
    for _ in range(TEST_BOT_QUESTIONS_PER_DAY):
        await client.post("/chat/test", json=ASK, headers=bearer())

    other = await client.post("/chat/test", json=ASK, headers=bearer("user_owner_b"))

    assert other.status_code == 200
    assert await questions_left(client) == 0
    assert await questions_left(client, "user_owner_b") == TEST_BOT_QUESTIONS_PER_DAY - 1


@pytest.mark.usefixtures("terraza", "clock")
async def test_a_failure_on_askits_side_gives_the_question_back(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.error = LlmError("status 500")

    response = await client.post("/chat/test", json=ASK, headers=bearer())

    assert response.status_code == 500
    assert await questions_left(client) == TEST_BOT_QUESTIONS_PER_DAY
    async with db_engine.connect() as connection:
        assert await connection.scalar(text("SELECT count(*) FROM messages")) == 0


@pytest.mark.usefixtures("terraza", "clock")
async def test_an_answer_past_the_time_cap_gives_the_question_back(
    client: AsyncClient, llm: FakeLlm, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The web stops waiting at 60 s and says the question didn't count: the API
    # gives up first, so that's true.
    monkeypatch.setattr("askit_api.chat.service.ANSWER_TIME_CAP_SECONDS", 0.01)
    llm.delay_seconds = 1
    llm.with_documents_replies = [ANSWER]

    response = await client.post("/chat/test", json=SIDE_BY_SIDE, headers=bearer())

    assert response.status_code == 500
    assert await questions_left(client) == TEST_BOT_QUESTIONS_PER_DAY


@pytest.mark.usefixtures("terraza", "clock")
async def test_a_failure_storing_the_answer_gives_the_question_back(
    client: AsyncClient, llm: FakeLlm, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def fail(*_args: object, **_kwargs: object) -> NoReturn:
        raise RuntimeError("the database went away")

    monkeypatch.setattr(ConversationsService, "record_message", fail)
    llm.with_documents_replies = [ANSWER]

    response = await client.post("/chat/test", json=ASK, headers=bearer())

    assert response.status_code == 500
    assert await questions_left(client) == TEST_BOT_QUESTIONS_PER_DAY


@pytest.mark.usefixtures("clock")
async def test_a_chat_of_another_channel_is_turned_down_before_it_counts(
    client: AsyncClient, terraza: UUID, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        demo_chat = await connection.scalar(
            text(
                "INSERT INTO conversations (business_id, channel) VALUES (:id, 'demo') RETURNING id"
            ),
            {"id": terraza},
        )

    response = await client.post(
        "/chat/test", json=ASK | {"conversation_id": str(demo_chat)}, headers=bearer()
    )

    assert response.status_code == 404
    assert await questions_left(client) == TEST_BOT_QUESTIONS_PER_DAY
