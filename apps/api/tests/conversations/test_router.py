"""Test chats stored and read back through the API: askit_app with Row-Level
Security, fakes for Voyage and DeepSeek."""

import json
from uuid import UUID, uuid4

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.chat.constants import ANSWER_PROMPT
from tests.conftest import FakeEmbeddings, FakeLlm, bearer
from tests.conversations.seed import seed_conversation
from tests.retrieval.seed import QUESTION, Passage, seed_passages, vector

pytestmark = pytest.mark.db

ASK = {"question": "¿Tienen opciones vegetarianas?", "locale": "es"}


def reply(*, answerable: bool = True, off_topic: bool = False) -> str:
    return json.dumps(
        {
            "language": "es",
            "answerable": answerable,
            "off_topic": off_topic,
            "answer": "Sí, risotto de hongos." if answerable else "",
            "citations": [{"passage": 1, "quote": "Risotto de hongos"}] if answerable else [],
        }
    )


@pytest.fixture
async def terraza(db_engine: AsyncEngine, embeddings: FakeEmbeddings) -> None:
    """The signed-in owner's business, with passages at known distances."""
    embeddings.query_vector = QUESTION
    async with db_engine.begin() as connection:
        await seed_passages(
            connection,
            "user_owner_a",
            [Passage("Risotto de hongos", vector(1.0)), Passage("Horario", vector(0.0, 1.0))],
        )


async def stored_messages(db_engine: AsyncEngine) -> list[dict[str, object]]:
    async with db_engine.connect() as connection:
        rows = await connection.execute(
            text(
                "SELECT m.*, c.channel, m.without_documents IS NULL AS is_single_answer"
                " FROM messages m JOIN conversations c ON c.id = m.conversation_id"
                " ORDER BY m.created_at, m.position"
            )
        )
        return [dict(row._mapping) for row in rows]


@pytest.mark.usefixtures("terraza")
async def test_a_test_question_is_stored_with_its_answer_and_usage(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [reply()]

    body = (await client.post("/chat/test", json=ASK, headers=bearer())).json()

    [message] = await stored_messages(db_engine)
    assert (message["id"], message["conversation_id"]) == (
        UUID(body["message_id"]),
        UUID(body["conversation_id"]),
    )
    assert (message["channel"], message["position"], message["question"]) == (
        "test",
        0,
        "¿Tienen opciones vegetarianas?",
    )
    assert (message["answerable"], message["refusal_reason"], message["language"]) == (
        True,
        None,
        "es",
    )
    assert (message["model"], message["prompt_version"], message["llm_calls"]) == (
        "deepseek-flash",
        ANSWER_PROMPT,
        1,
    )
    assert (message["input_tokens"], message["output_tokens"]) == (1000, 100)
    assert message["cost_micro_usd"] == body["usage"]["cost_micro_usd"] > 0
    # SQL NULL, not a JSON null: usage queries tell compared questions by it.
    assert message["is_single_answer"] is True
    citations = message["citations"]
    assert isinstance(citations, list)
    assert [(citation["content"], citation["quote"]) for citation in citations] == [
        ("Risotto de hongos", "Risotto de hongos")
    ]


@pytest.mark.usefixtures("terraza")
async def test_the_next_question_continues_the_conversation(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [reply(), reply(answerable=False)]

    first = (await client.post("/chat/test", json=ASK, headers=bearer())).json()
    second = (
        await client.post(
            "/chat/test",
            json=ASK | {"conversation_id": first["conversation_id"]},
            headers=bearer(),
        )
    ).json()

    assert second["conversation_id"] == first["conversation_id"]
    messages = await stored_messages(db_engine)
    assert [message["position"] for message in messages] == [0, 1]
    assert messages[1]["refusal_reason"] == "NOT_ANSWERABLE"


@pytest.mark.usefixtures("terraza")
async def test_side_by_side_keeps_the_answer_without_documents(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [reply()]
    llm.without_documents_replies = ['{"answer": "Sí, pizza margarita."}']

    await client.post("/chat/test", json=ASK | {"mode": "side_by_side"}, headers=bearer())

    [message] = await stored_messages(db_engine)
    without_documents = message["without_documents"]
    assert isinstance(without_documents, dict)
    assert without_documents["answer"] == "Sí, pizza margarita."
    assert without_documents["prompt_version"] == "answer_without_documents.v1"
    assert without_documents["llm_calls"] == 1


async def test_a_refusal_without_passages_is_stored_without_a_model(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    await client.post("/chat/test", json=ASK, headers=bearer())

    [message] = await stored_messages(db_engine)
    assert (message["answerable"], message["refusal_reason"]) == (False, "NO_PASSAGES")
    assert (message["model"], message["prompt_version"], message["llm_calls"]) == (None, None, 0)
    assert message["cost_micro_usd"] == 0
    assert llm.calls == []


async def test_an_unknown_conversation_is_not_found_before_asking_the_model(
    client: AsyncClient, llm: FakeLlm
) -> None:
    response = await client.post(
        "/chat/test", json=ASK | {"conversation_id": str(uuid4())}, headers=bearer()
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "CONVERSATION_NOT_FOUND"
    assert llm.calls == []


@pytest.mark.usefixtures("terraza")
async def test_another_business_conversation_is_not_found(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [reply()]
    owned = (await client.post("/chat/test", json=ASK, headers=bearer())).json()
    conversation_id = owned["conversation_id"]

    continued = await client.post(
        "/chat/test",
        json=ASK | {"conversation_id": conversation_id},
        headers=bearer("user_owner_b"),
    )
    opened = await client.get(f"/conversations/{conversation_id}", headers=bearer("user_owner_b"))
    listed = await client.get("/conversations", headers=bearer("user_owner_b"))

    assert continued.status_code == opened.status_code == 404
    assert listed.json() == {"conversations": []}


@pytest.mark.usefixtures("terraza")
async def test_lists_the_latest_conversation_first_with_its_counts(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [
        reply(),
        reply(answerable=False),
        reply(answerable=False, off_topic=True),
    ]
    answered = (await client.post("/chat/test", json=ASK, headers=bearer())).json()
    undocumented = (
        await client.post(
            "/chat/test", json=ASK | {"question": "¿Tienen parqueadero?"}, headers=bearer()
        )
    ).json()
    off_topic = (
        await client.post(
            "/chat/test", json=ASK | {"question": "¿Y los dinosaurios?"}, headers=bearer()
        )
    ).json()

    async def filtered(answer: str) -> list[str]:
        response = await client.get(f"/conversations?answer={answer}", headers=bearer())
        return [conversation["id"] for conversation in response.json()["conversations"]]

    listed = (await client.get("/conversations", headers=bearer())).json()["conversations"]

    assert [conversation["id"] for conversation in listed] == [
        off_topic["conversation_id"],
        undocumented["conversation_id"],
        answered["conversation_id"],
    ]
    latest = listed[1]
    assert (latest["channel"], latest["first_question"], latest["languages"]) == (
        "test",
        "¿Tienen parqueadero?",
        ["es"],
    )
    assert [
        (c["message_count"], c["answered_count"], c["not_documented_count"], c["off_topic_count"])
        for c in listed
    ] == [(1, 0, 0, 1), (1, 0, 1, 0), (1, 1, 0, 0)]
    assert await filtered("answered") == [answered["conversation_id"]]
    assert await filtered("not_documented") == [undocumented["conversation_id"]]
    assert await filtered("off_topic") == [off_topic["conversation_id"]]


async def test_the_link_chats_have_a_channel_of_their_own(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        link_chat = await seed_conversation(connection, "user_owner_a", channel="link")

    listed = (await client.get("/conversations?channel=link", headers=bearer())).json()
    tests = (await client.get("/conversations?channel=test", headers=bearer())).json()
    opened = await client.get(f"/conversations/{link_chat.conversation_id}", headers=bearer())

    assert [chat["channel"] for chat in listed["conversations"]] == ["link"]
    assert tests["conversations"] == []
    assert opened.json()["channel"] == "link"


@pytest.mark.usefixtures("terraza")
async def test_a_conversation_tells_each_kind_of_refusal(client: AsyncClient, llm: FakeLlm) -> None:
    llm.with_documents_replies = [
        reply(),
        reply(answerable=False),
        reply(answerable=False, off_topic=True),
    ]
    first = (await client.post("/chat/test", json=ASK, headers=bearer())).json()
    conversation_id = first["conversation_id"]
    for _ in range(2):
        await client.post(
            "/chat/test", json=ASK | {"conversation_id": conversation_id}, headers=bearer()
        )

    opened = (await client.get(f"/conversations/{conversation_id}", headers=bearer())).json()

    assert [message["refusal_kind"] for message in opened["messages"]] == [
        None,
        "not_documented",
        "off_topic",
    ]


@pytest.mark.usefixtures("terraza")
async def test_opens_a_conversation_with_its_citations(client: AsyncClient, llm: FakeLlm) -> None:
    llm.with_documents_replies = [reply()]
    llm.without_documents_replies = ['{"answer": "Sí, pizza margarita."}']
    asked = (
        await client.post("/chat/test", json=ASK | {"mode": "side_by_side"}, headers=bearer())
    ).json()

    response = await client.get(f"/conversations/{asked['conversation_id']}", headers=bearer())

    assert response.status_code == 200
    [message] = response.json()["messages"]
    assert (message["question"], message["answerable"], message["answer"]) == (
        "¿Tienen opciones vegetarianas?",
        True,
        "Sí, risotto de hongos.",
    )
    [citation] = message["citations"]
    assert citation["location"] == {"kind": "section", "section": "Risotto de hongos"}
    assert citation["quote"] == "Risotto de hongos"
    assert message["without_documents_answer"] == "Sí, pizza margarita."
