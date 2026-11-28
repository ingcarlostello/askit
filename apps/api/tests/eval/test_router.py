"""The evaluation endpoint (rules, 1): it only exists in development, takes the
internal secret, answers like the chat with the configuration it's asked for,
and stores nothing. askit_app with Row-Level Security, fakes for Voyage and
DeepSeek."""

import json
from collections.abc import AsyncIterator
from uuid import UUID, uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.chat.constants import ANSWER_PROMPT
from askit_api.documents.router import get_embedding_provider
from askit_api.eval.router import get_llm_for_model
from askit_api.llm.base import LlmProvider
from askit_api.llm.pricing import DeepSeekModel
from askit_api.main import create_app
from askit_api.retrieval.constants import DEFAULT_TOP_K
from tests.conftest import (
    INTERNAL_SECRET,
    TEST_APP_DATABASE_URL,
    FakeEmbeddings,
    FakeLlm,
    make_settings,
)
from tests.retrieval.seed import QUESTION, Passage, seed_passages, vector

SECRET = {"X-Internal-Secret": INTERNAL_SECRET}
QUESTION_TEXT = "¿Tienen opciones vegetarianas?"


def ask(business_id: UUID, **overrides: object) -> dict[str, object]:
    return {"business_id": str(business_id), "question": QUESTION_TEXT, "locale": "es", **overrides}


def citing_first_passage() -> str:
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
async def eval_client(embeddings: FakeEmbeddings, llm: FakeLlm) -> AsyncIterator[AsyncClient]:
    """The API with the evaluation endpoint turned on, as in development."""
    settings = make_settings(TEST_APP_DATABASE_URL).model_copy(
        update={"eval_endpoint_enabled": True}
    )
    app = create_app(settings)

    def llm_for(model: DeepSeekModel) -> LlmProvider:
        llm.model = model
        return llm

    app.dependency_overrides[get_embedding_provider] = lambda: embeddings
    app.dependency_overrides[get_llm_for_model] = lambda: llm_for
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client,
    ):
        yield client


@pytest.fixture
async def terraza(db_engine: AsyncEngine, embeddings: FakeEmbeddings) -> UUID:
    """A business with passages at known distances: 0.894, 0.447 and 0."""
    embeddings.query_vector = QUESTION
    async with db_engine.begin() as connection:
        seeded = await seed_passages(
            connection,
            "user_owner_a",
            [
                Passage("Risotto de hongos", vector(1.0)),
                Passage("Lasaña de berenjena", vector(0.0, 1.0)),
                Passage("Horario de cocina", vector(0.0, 0.0, 1.0)),
            ],
        )
    return seeded.business_id


async def test_the_endpoint_is_not_registered_unless_turned_on(client: AsyncClient) -> None:
    response = await client.post("/eval/ask", json=ask(uuid4()), headers=SECRET)

    assert response.status_code == 404


async def test_it_needs_the_internal_secret(eval_client: AsyncClient) -> None:
    response = await eval_client.post("/eval/ask", json=ask(uuid4()))

    assert response.status_code == 401


async def test_it_stays_out_of_the_openapi(eval_client: AsyncClient) -> None:
    paths = (await eval_client.get("/openapi.json")).json()["paths"]

    assert not any(path.startswith("/eval") for path in paths)


@pytest.mark.parametrize(
    "overrides",
    [
        pytest.param({"top_k": 0}, id="top-k-too-small"),
        pytest.param({"top_k": 21}, id="top-k-too-big"),
        pytest.param({"similarity_threshold": 1}, id="threshold-not-below-1"),
        pytest.param({"model": "gpt-5"}, id="unknown-model"),
        pytest.param({"mode": "side_by_side"}, id="unknown-field"),
    ],
)
async def test_it_refuses_settings_it_cant_apply(
    eval_client: AsyncClient, overrides: dict[str, object]
) -> None:
    response = await eval_client.post("/eval/ask", json=ask(uuid4(), **overrides), headers=SECRET)

    assert response.status_code == 422


async def test_compares_every_pair_of_questions_with_their_query_vectors(
    eval_client: AsyncClient, embeddings: FakeEmbeddings
) -> None:
    questions = ["¿Tienen parqueadero?", "Is there parking nearby?", "¿Aceptan Nequi?"]

    response = await eval_client.post(
        "/eval/similarities", json={"questions": questions}, headers=SECRET
    )

    assert response.status_code == 200
    body = response.json()
    assert body["embedding_model"] == "fake-embeddings"
    assert embeddings.queries == questions
    similarities = body["similarities"]
    assert [len(row) for row in similarities] == [3, 3, 3]
    # The fake's vectors all point the same way, so every pair is alike.
    assert all(value == pytest.approx(1.0) for row in similarities for value in row)


@pytest.mark.parametrize(
    "questions",
    [
        pytest.param(["¿Tienen parqueadero?"], id="one-question"),
        pytest.param(["¿Tienen parqueadero?", "  "], id="a-blank-question"),
        pytest.param([f"¿Pregunta {number}?" for number in range(201)], id="too-many"),
    ],
)
async def test_similarities_refuses_what_it_cant_compare(
    eval_client: AsyncClient, questions: list[str]
) -> None:
    response = await eval_client.post(
        "/eval/similarities", json={"questions": questions}, headers=SECRET
    )

    assert response.status_code == 422


@pytest.mark.db
async def test_answers_with_the_api_settings_and_stores_nothing(
    eval_client: AsyncClient, terraza: UUID, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [citing_first_passage()]

    response = await eval_client.post("/eval/ask", json=ask(terraza), headers=SECRET)

    assert response.status_code == 200
    body = response.json()
    assert (body["answerable"], body["answer"], body["refusal_reason"]) == (
        True,
        "Sí, risotto de hongos.",
        None,
    )
    assert body["config"] == {
        "top_k": DEFAULT_TOP_K,
        "similarity_threshold": 0.3,
        "model": "deepseek-flash",
        "prompt_version": ANSWER_PROMPT,
    }
    assert [passage["cited"] for passage in body["passages"]] == [True, False, False]
    assert body["usage"]["model"] == "deepseek-flash"
    # One call to the fake model, which says it took 5 ms.
    assert body["timings"]["model_ms"] == 5
    assert body["timings"]["embedding_ms"] >= 0
    assert body["timings"]["search_ms"] >= 0
    assert body["timings"]["total_ms"] >= 0
    async with db_engine.connect() as connection:
        stored = await connection.execute(
            text("SELECT (SELECT count(*) FROM conversations), (SELECT count(*) FROM messages)")
        )
        assert tuple(stored.one()) == (0, 0)


@pytest.mark.db
async def test_the_settings_asked_for_change_the_search_the_threshold_and_the_model(
    eval_client: AsyncClient, terraza: UUID, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [citing_first_passage()]

    body = (
        await eval_client.post(
            "/eval/ask",
            json=ask(terraza, top_k=2, similarity_threshold=0.5, model="deepseek-v4-pro"),
            headers=SECRET,
        )
    ).json()

    assert [passage["content"] for passage in body["passages"]] == [
        "Risotto de hongos",
        "Lasaña de berenjena",
    ]
    # Only the passage at 0.894 reaches 0.5, so the model sees only that one.
    [(_, prompt)] = llm.calls
    assert '<passage number="1"' in prompt
    assert '<passage number="2"' not in prompt
    assert body["usage"]["model"] == "deepseek-v4-pro"
    assert body["config"] == {
        "top_k": 2,
        "similarity_threshold": 0.5,
        "model": "deepseek-v4-pro",
        "prompt_version": ANSWER_PROMPT,
    }


@pytest.mark.db
async def test_a_threshold_above_every_passage_refuses_without_the_model(
    eval_client: AsyncClient, terraza: UUID, llm: FakeLlm
) -> None:
    body = (
        await eval_client.post(
            "/eval/ask", json=ask(terraza, similarity_threshold=0.95), headers=SECRET
        )
    ).json()

    assert (body["answerable"], body["refusal_kind"], body["refusal_reason"]) == (
        False,
        "off_topic",
        "BELOW_THRESHOLD",
    )
    assert llm.calls == []
    assert body["timings"]["model_ms"] == 0


@pytest.mark.db
async def test_a_business_is_answered_only_from_its_own_passages(
    eval_client: AsyncClient, db_engine: AsyncEngine, embeddings: FakeEmbeddings
) -> None:
    embeddings.query_vector = QUESTION
    async with db_engine.begin() as connection:
        terraza = await seed_passages(
            connection, "user_owner_a", [Passage("Risotto de hongos", vector(1.0))]
        )
        # The question's own direction: a search that crossed businesses would find it first.
        await seed_passages(connection, "user_owner_b", [Passage("Menú de El Fogón", QUESTION)])

    body = (
        await eval_client.post("/eval/ask", json=ask(terraza.business_id), headers=SECRET)
    ).json()

    assert [passage["content"] for passage in body["passages"]] == ["Risotto de hongos"]


@pytest.mark.db
async def test_an_unknown_business_is_not_found(
    eval_client: AsyncClient, db_engine: AsyncEngine
) -> None:
    response = await eval_client.post("/eval/ask", json=ask(uuid4()), headers=SECRET)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "BUSINESS_NOT_FOUND"
