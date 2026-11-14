"""Test my bot through the API: askit_app with Row-Level Security, fakes for
Voyage and DeepSeek."""

import json

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.chat.constants import (
    ANSWER_PROMPT,
    ANSWER_WITHOUT_DOCUMENTS_PROMPT,
    REFUSALS,
)
from askit_api.prompts.loader import load_prompt
from tests.conftest import FakeEmbeddings, FakeLlm, bearer
from tests.retrieval.seed import QUESTION, Passage, seed_passages, vector

pytestmark = pytest.mark.db

ASK = {"question": "¿Tienen opciones vegetarianas?", "locale": "es"}
# Points away from every passage of `terraza`: no similarity reaches the threshold.
UNRELATED = vector(0.0, 0.0, 0.0, 1.0)
# The off-topic refusal of a business with no name yet.
OFF_TOPIC = {
    "en": "I can only answer with this business's information, and that isn't in it.",
    "es": "Solo puedo responder con la información de este negocio, y eso no aparece en ella.",
}
TERRAZA_ASSISTANT = {
    "name": "La Terraza",
    "greeting_en": None,
    "greeting_es": None,
    "contact": {"kind": "whatsapp", "value": "+57 300 000 0000"},
}


def reply(
    *citations: tuple[int, str],
    language: str = "es",
    answerable: bool = True,
    off_topic: bool = False,
) -> str:
    return json.dumps(
        {
            "language": language,
            "answerable": answerable,
            "off_topic": off_topic,
            "answer": "Sí, risotto de hongos." if answerable else "",
            "citations": [{"passage": number, "quote": quote} for number, quote in citations],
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
            [
                Passage("Risotto de hongos", vector(1.0)),
                Passage("Lasaña de berenjena", vector(0.0, 1.0)),
                Passage("Horario de cocina", vector(0.0, 0.0, 1.0)),
            ],
        )


@pytest.mark.usefixtures("terraza")
async def test_answers_citing_the_passages_found(client: AsyncClient, llm: FakeLlm) -> None:
    llm.with_documents_replies = [reply((1, "Risotto  de hongos"))]

    response = await client.post("/chat/test", json=ASK, headers=bearer())

    assert response.status_code == 200
    body = response.json()
    assert (body["answerable"], body["answer"], body["language"]) == (
        True,
        "Sí, risotto de hongos.",
        "es",
    )
    passages = body["passages"]
    assert [passage["content"] for passage in passages] == [
        "Risotto de hongos",
        "Lasaña de berenjena",
        "Horario de cocina",
    ]
    assert [passage["cited"] for passage in passages] == [True, False, False]
    assert [passage["quote"] for passage in passages] == ["Risotto de hongos", None, None]
    assert passages[0]["relevance"] == pytest.approx(0.894, abs=1e-3)
    assert passages[0]["location"] == {"kind": "section", "section": "Risotto de hongos"}
    assert passages[0]["format"] == "md"
    assert body["usage"]["model"] == "deepseek-flash"
    assert body["usage"]["input_tokens"] == 1000
    assert body["usage"]["cost_micro_usd"] > 0
    assert body["without_documents"] is None
    assert body["refusal_kind"] is None
    system, user = llm.calls[0]
    assert system == load_prompt(ANSWER_PROMPT)
    assert '<passage number="1" source="carta.md, section Risotto de hongos">' in user
    assert user.endswith("<question>\n¿Tienen opciones vegetarianas?\n</question>")


@pytest.mark.usefixtures("terraza")
async def test_an_invented_citation_becomes_the_refusal(client: AsyncClient, llm: FakeLlm) -> None:
    llm.with_documents_replies = [reply((7, "Paella"))]

    body = (await client.post("/chat/test", json=ASK, headers=bearer())).json()

    assert body["answerable"] is False
    assert body["answer"] in REFUSALS["es"]
    assert body["refusal_kind"] == "not_documented"
    assert not any(passage["cited"] for passage in body["passages"])
    assert len(llm.calls) == 1


@pytest.mark.usefixtures("terraza")
async def test_a_question_the_model_finds_off_topic_gets_its_own_refusal(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [reply(answerable=False, off_topic=True)]

    body = (await client.post("/chat/test", json=ASK, headers=bearer())).json()

    assert body["answerable"] is False
    assert body["answer"] == OFF_TOPIC["es"]
    assert body["refusal_kind"] == "off_topic"


@pytest.mark.usefixtures("terraza")
async def test_a_question_about_the_business_that_isnt_documented_says_so(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [reply(answerable=False)]

    body = (await client.post("/chat/test", json=ASK, headers=bearer())).json()

    assert body["answer"] in REFUSALS["es"]
    assert body["refusal_kind"] == "not_documented"


@pytest.mark.usefixtures("terraza")
async def test_the_off_topic_refusal_names_the_business_without_its_channel(
    client: AsyncClient, llm: FakeLlm
) -> None:
    await client.put("/assistant", json=TERRAZA_ASSISTANT, headers=bearer())
    llm.with_documents_replies = [reply(answerable=False, off_topic=True)]

    body = (await client.post("/chat/test", json=ASK, headers=bearer())).json()

    assert body["answer"] == (
        "Solo puedo responder con la información de La Terraza, y eso no aparece en ella."
    )


@pytest.mark.usefixtures("terraza")
async def test_a_refusal_for_what_isnt_documented_ends_with_the_channel_and_is_stored_so(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    await client.put("/assistant", json=TERRAZA_ASSISTANT, headers=bearer())
    llm.with_documents_replies = [reply(answerable=False)]

    body = (await client.post("/chat/test", json=ASK, headers=bearer())).json()

    sentence = " Te recomiendo contactar a La Terraza por WhatsApp al +57 300 000 0000."
    assert body["answer"].endswith(sentence)
    assert body["answer"].removesuffix(sentence) in REFUSALS["es"]
    async with db_engine.connect() as connection:
        stored = await connection.scalar(text("SELECT answer FROM messages"))
    assert stored == body["answer"]


@pytest.mark.usefixtures("terraza")
async def test_a_reply_that_isnt_the_expected_json_is_tried_once_more(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = ["Sí, tenemos risotto.", reply((1, "Risotto de hongos"))]

    body = (await client.post("/chat/test", json=ASK, headers=bearer())).json()

    assert body["answerable"] is True
    assert len(llm.calls) == 2
    # Both calls are paid for.
    assert body["usage"]["input_tokens"] == 2000


@pytest.mark.usefixtures("terraza")
async def test_two_invalid_replies_give_the_refusal_in_the_language_of_the_question(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = ["", "{}"]

    body = (await client.post("/chat/test", json=ASK | {"locale": "en"}, headers=bearer())).json()

    assert (body["answerable"], body["language"]) == (False, "es")
    assert body["answer"] in REFUSALS["es"]
    assert len(llm.calls) == 2


@pytest.mark.usefixtures("terraza")
async def test_refuses_without_the_model_when_no_passage_reaches_the_threshold(
    client: AsyncClient, llm: FakeLlm, embeddings: FakeEmbeddings, db_engine: AsyncEngine
) -> None:
    embeddings.query_vector = UNRELATED

    body = (await client.post("/chat/test", json=ASK, headers=bearer())).json()

    assert body["answerable"] is False
    assert body["answer"] == OFF_TOPIC["es"]
    assert body["refusal_kind"] == "off_topic"
    assert llm.calls == []
    assert (body["usage"]["model"], body["usage"]["cost_micro_usd"]) == (None, 0)
    # The owner still sees what the search found, and why it wasn't enough.
    assert [passage["cited"] for passage in body["passages"]] == [False, False, False]
    async with db_engine.connect() as connection:
        reason = await connection.scalar(text("SELECT refusal_reason FROM messages"))
    assert reason == "BELOW_THRESHOLD"


@pytest.mark.usefixtures("terraza")
async def test_the_refusal_without_the_model_is_in_the_language_of_the_question(
    client: AsyncClient, embeddings: FakeEmbeddings
) -> None:
    embeddings.query_vector = UNRELATED
    question = "What year did the dinosaurs go extinct?"

    body = (
        await client.post("/chat/test", json=ASK | {"question": question}, headers=bearer())
    ).json()

    assert (body["answerable"], body["language"]) == (False, "en")
    assert body["answer"] == OFF_TOPIC["en"]


@pytest.mark.usefixtures("terraza")
async def test_the_model_only_gets_the_passages_that_reach_the_threshold(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [reply((1, "Risotto de hongos"))]

    body = (await client.post("/chat/test", json=ASK, headers=bearer())).json()

    _system, user = llm.calls[0]
    assert "Risotto de hongos" in user
    assert "Horario de cocina" not in user
    # The panel still lists all of them.
    assert len(body["passages"]) == 3


@pytest.mark.usefixtures("terraza")
async def test_citing_a_passage_below_the_threshold_becomes_the_refusal(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [reply((3, "Horario de cocina"))]

    body = (await client.post("/chat/test", json=ASK, headers=bearer())).json()

    assert body["answerable"] is False
    assert not any(passage["cited"] for passage in body["passages"])


@pytest.mark.usefixtures("terraza")
async def test_side_by_side_below_the_threshold_still_answers_without_documents(
    client: AsyncClient, llm: FakeLlm, embeddings: FakeEmbeddings
) -> None:
    embeddings.query_vector = UNRELATED
    llm.without_documents_replies = ['{"answer": "Hace 66 millones de años."}']

    body = (
        await client.post("/chat/test", json=ASK | {"mode": "side_by_side"}, headers=bearer())
    ).json()

    assert body["answerable"] is False
    assert body["without_documents"]["answer"] == "Hace 66 millones de años."
    assert [system for system, _user in llm.calls] == [load_prompt(ANSWER_WITHOUT_DOCUMENTS_PROMPT)]


@pytest.mark.usefixtures("terraza")
async def test_refuses_in_the_language_of_the_question(client: AsyncClient, llm: FakeLlm) -> None:
    llm.with_documents_replies = [reply(language="en", answerable=False)]

    body = (await client.post("/chat/test", json=ASK, headers=bearer())).json()

    assert (body["answerable"], body["language"]) == (False, "en")
    assert body["answer"] in REFUSALS["en"]


async def test_refuses_without_the_model_when_no_passage_is_found(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    body = (await client.post("/chat/test", json=ASK, headers=bearer())).json()

    assert body["answerable"] is False
    assert body["answer"] in REFUSALS["es"]
    assert body["passages"] == []
    assert body["usage"]["cost_micro_usd"] == 0
    assert llm.calls == []


@pytest.mark.usefixtures("terraza")
async def test_side_by_side_also_answers_without_documents(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [reply((1, "Risotto de hongos"))]
    llm.without_documents_replies = ['{"answer": "Sí, pizza margarita y tacos de coliflor."}']

    body = (
        await client.post("/chat/test", json=ASK | {"mode": "side_by_side"}, headers=bearer())
    ).json()

    assert body["answerable"] is True
    made_up = body["without_documents"]
    assert made_up["answer"] == "Sí, pizza margarita y tacos de coliflor."
    assert made_up["usage"]["output_tokens"] == 100
    prompts = {system for system, _user in llm.calls}
    assert prompts == {load_prompt(ANSWER_PROMPT), load_prompt(ANSWER_WITHOUT_DOCUMENTS_PROMPT)}


@pytest.mark.usefixtures("terraza")
async def test_a_failed_answer_without_documents_leaves_the_real_one(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [reply((1, "Risotto de hongos"))]
    llm.without_documents_replies = ["", ""]

    body = (
        await client.post("/chat/test", json=ASK | {"mode": "side_by_side"}, headers=bearer())
    ).json()

    assert body["answerable"] is True
    assert body["without_documents"] is None


async def test_needs_a_signed_in_owner(client: AsyncClient) -> None:
    response = await client.post("/chat/test", json=ASK)

    assert response.status_code == 401


async def test_rejects_an_empty_question(client: AsyncClient) -> None:
    response = await client.post("/chat/test", json=ASK | {"question": "   "}, headers=bearer())

    assert response.status_code == 422
    assert response.json()["error"]["params"]["fields"] == ["question"]
