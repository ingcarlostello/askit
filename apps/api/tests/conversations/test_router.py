"""Test chats stored and read back through the API: askit_app with Row-Level
Security, fakes for Voyage and DeepSeek."""

import json
from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.chat.constants import ANSWER_PROMPT
from tests.conftest import FakeEmbeddings, FakeLlm, bearer
from tests.conversations.seed import seed_conversation, seed_conversations
from tests.retrieval.seed import QUESTION, Passage, seed_passages, vector
from tests.uncovered.seed import Asked, GroupSetup, add_business, add_chat, add_group

pytestmark = pytest.mark.db

ASK = {"question": "¿Tienen opciones vegetarianas?", "locale": "es"}
FULL_WIDTH_DIGITS = "".join(chr(0xFF10 + int(digit)) for digit in "1764")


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


async def test_a_test_chat_refusal_never_becomes_an_uncovered_question(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    await client.post("/chat/test", json=ASK, headers=bearer())

    [message] = await stored_messages(db_engine)
    assert message["answerable"] is False
    async with db_engine.connect() as connection:
        recorded = await connection.scalar(text("SELECT count(*) FROM uncovered_questions"))
    assert recorded == 0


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
    assert listed.json() == {"conversations": [], "next_cursor": None}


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


async def test_pages_reach_the_oldest_conversation_without_repeating_or_skipping_any(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        await seed_conversations(connection, "user_owner_a", 120)
        newest_first = (
            await connection.execute(
                text("SELECT id FROM conversations ORDER BY updated_at DESC, id DESC")
            )
        ).scalars()
        expected = [str(conversation_id) for conversation_id in newest_first]

    listed: list[str] = []
    sizes: list[int] = []
    query = ""
    while True:
        page = (await client.get(f"/conversations{query}", headers=bearer())).json()
        listed += [conversation["id"] for conversation in page["conversations"]]
        sizes.append(len(page["conversations"]))
        if page["next_cursor"] is None:
            break
        query = f"?before={page['next_cursor']}"

    assert sizes == [50, 50, 20]
    assert listed == expected


async def test_a_page_keeps_its_filters(client: AsyncClient, db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        await seed_conversations(connection, "user_owner_a", 60)
    first = (await client.get("/conversations?answer=not_documented", headers=bearer())).json()

    async def next_page(answer: str) -> tuple[int, str | None]:
        params = {"answer": answer, "before": first["next_cursor"]}
        page = (await client.get("/conversations", params=params, headers=bearer())).json()
        return len(page["conversations"]), page["next_cursor"]

    assert len(first["conversations"]) == 50
    assert await next_page("not_documented") == (10, None)
    assert await next_page("answered") == (0, None)


@pytest.mark.parametrize(
    "before",
    [
        "abc",
        "1764169445123457_not-a-uuid",
        f"123456789012345678_{uuid4()}",
        # Full-width digits, which a Unicode \d would have taken.
        f"{FULL_WIDTH_DIGITS}_{uuid4()}",
    ],
)
async def test_a_cursor_that_isnt_one_is_a_validation_error(
    client: AsyncClient, before: str
) -> None:
    response = await client.get("/conversations", params={"before": before}, headers=bearer())

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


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


async def test_a_refused_question_says_the_uncovered_group_it_joined(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    asked_at = datetime(2026, 11, 26, 19, 58, tzinfo=UTC)
    async with db_engine.begin() as connection:
        esquina = await add_business(connection, "user_owner_a")
        parking = await add_group(
            connection,
            esquina,
            [Asked("¿Tienen parqueadero?", asked_at), Asked("¿Hay parqueadero?", asked_at)],
            GroupSetup(owner_kind="off_topic", status="dismissed"),
        )
        # A refusal no group holds, as one from before the release would be.
        [unrecorded] = await add_chat(connection, esquina, ["¿Tienen terraza?"])
        unrecorded_chat = (
            await connection.execute(
                text("SELECT conversation_id FROM messages WHERE id = :id"), {"id": unrecorded}
            )
        ).scalar_one()

    grouped = (
        await client.get(f"/conversations/{parking.conversation_ids[1]}", headers=bearer())
    ).json()
    plain = (await client.get(f"/conversations/{unrecorded_chat}", headers=bearer())).json()

    # The group's list is the owner's, and its times count all its questions.
    assert grouped["messages"][0]["uncovered"] == {
        "group_id": str(parking.id),
        "kind": "off_topic",
        "status": "dismissed",
        "times": 2,
    }
    assert plain["messages"][0]["uncovered"] is None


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
