"""The chat with two businesses in the database, through the API: askit_app with
Row-Level Security, fakes for Voyage and DeepSeek. Nothing of one business
reaches the other's answer, prompt or stored messages."""

import json

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.chat.constants import REFUSALS
from tests.conftest import FakeEmbeddings, FakeLlm, bearer
from tests.retrieval.seed import QUESTION, Catalog, Passage, seed_passages, vector

pytestmark = pytest.mark.db

ASK = {"question": "¿Cuánto cuesta el menú del día?", "locale": "es"}
TERRAZA_MENU = "El menú del día de La Terraza cuesta 25.000 pesos."
FOGON_MENU = "El menú del día de El Fogón cuesta 40.000 pesos."


def reply_citing(passage: str) -> str:
    return json.dumps(
        {
            "language": "es",
            "answerable": True,
            "off_topic": False,
            "answer": "Eso cuesta el menú del día.",
            "citations": [{"passage": 1, "quote": passage}],
        }
    )


@pytest.fixture
async def rivals(db_engine: AsyncEngine, embeddings: FakeEmbeddings) -> Catalog:
    """Two restaurants with the same kind of passage. B's is the question's own
    direction: a search that crossed businesses would give it to A first."""
    embeddings.query_vector = QUESTION
    async with db_engine.begin() as connection:
        return Catalog(
            a=await seed_passages(connection, "user_owner_a", [Passage(TERRAZA_MENU, vector(1.0))]),
            b=await seed_passages(connection, "user_owner_b", [Passage(FOGON_MENU, QUESTION)]),
        )


@pytest.mark.usefixtures("rivals")
async def test_each_business_is_answered_only_from_its_own_documents(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [reply_citing(TERRAZA_MENU), reply_citing(FOGON_MENU)]

    terraza = (await client.post("/chat/test", json=ASK, headers=bearer("user_owner_a"))).json()
    fogon = (await client.post("/chat/test", json=ASK, headers=bearer("user_owner_b"))).json()

    assert [passage["content"] for passage in terraza["passages"]] == [TERRAZA_MENU]
    assert [passage["content"] for passage in fogon["passages"]] == [FOGON_MENU]
    [(_, terraza_prompt), (_, fogon_prompt)] = llm.calls
    assert TERRAZA_MENU in terraza_prompt
    assert FOGON_MENU not in terraza_prompt
    assert FOGON_MENU in fogon_prompt
    assert TERRAZA_MENU not in fogon_prompt


async def test_each_exchange_is_stored_with_the_business_that_asked(
    client: AsyncClient, llm: FakeLlm, rivals: Catalog, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [reply_citing(TERRAZA_MENU), reply_citing(FOGON_MENU)]

    await client.post("/chat/test", json=ASK, headers=bearer("user_owner_a"))
    await client.post("/chat/test", json=ASK, headers=bearer("user_owner_b"))

    async with db_engine.connect() as connection:
        rows = (await connection.execute(text("SELECT business_id, citations FROM messages"))).all()
    assert {row.business_id: [cited["chunk_id"] for cited in row.citations] for row in rows} == {
        rivals.a.business_id: [str(rivals.a.chunk_ids[TERRAZA_MENU])],
        rivals.b.business_id: [str(rivals.b.chunk_ids[FOGON_MENU])],
    }


@pytest.mark.usefixtures("rivals")
async def test_a_refusal_never_takes_another_business_name_or_channel(
    client: AsyncClient, llm: FakeLlm
) -> None:
    fogon = {
        "name": "El Fogón",
        "greeting_en": None,
        "greeting_es": None,
        "contact": {"kind": "phone", "value": "+57 607 111 1111"},
    }
    await client.put("/assistant", json=fogon, headers=bearer("user_owner_b"))
    llm.with_documents_replies = [
        json.dumps({"language": "es", "answerable": False, "off_topic": off_topic})
        for off_topic in (False, True)
    ]

    not_documented, off_topic = [
        (await client.post("/chat/test", json=ASK, headers=bearer("user_owner_a"))).json()
        for _ in range(2)
    ]

    assert not_documented["answer"] in REFUSALS["es"]
    assert off_topic["answer"] == (
        "Solo puedo responder con la información de este negocio, y eso no aparece en ella."
    )


async def test_a_business_without_documents_finds_nothing_in_another_one(
    client: AsyncClient, llm: FakeLlm, embeddings: FakeEmbeddings, db_engine: AsyncEngine
) -> None:
    embeddings.query_vector = QUESTION
    async with db_engine.begin() as connection:
        await seed_passages(connection, "user_owner_b", [Passage(FOGON_MENU, QUESTION)])

    body = (await client.post("/chat/test", json=ASK, headers=bearer("user_owner_a"))).json()

    assert body["answerable"] is False
    assert body["passages"] == []
    assert llm.calls == []
