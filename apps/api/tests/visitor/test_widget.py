"""A business's widget through the API (plan, 8.3d; ADR 0009): only askit.site's
server calls it, with the internal secret and the visitor's IP. Every question
carries the window's embed token, checked against the widget's current sites.
askit_app with Row-Level Security, fakes for Voyage and DeepSeek."""

import json
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from fastapi import FastAPI
from httpx import AsyncClient, Response
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.limits.dependencies import get_now
from askit_api.visitor.tokens import read_embed_token, sign_embed_token, sign_visitor_token
from tests.conftest import (
    INTERNAL_SECRET,
    TEST_MONTHLY_QUESTION_LIMIT,
    TEST_VISITOR_TOKEN_SECRET,
    FakeEmbeddings,
    FakeLlm,
)
from tests.retrieval.seed import QUESTION, Passage, seed_passages, vector

pytestmark = pytest.mark.db

SECRET = TEST_VISITOR_TOKEN_SECRET.encode()
SITE = "https://laterraza.co"
ASK = {"question": "¿Tienen opciones vegetarianas?", "locale": "es"}
# 15:00 UTC on 2026-11-17: the month runs until 2026-12-01.
NOW = datetime(2026, 11, 17, 15, 0, tzinfo=UTC)
SERVER = {"X-Internal-Secret": INTERNAL_SECRET, "X-Client-IP": "203.0.113.7"}


def reply() -> str:
    return json.dumps(
        {
            "language": "es",
            "answerable": True,
            "off_topic": False,
            "answer": "Sí, risotto de hongos.",
            "citations": [{"passage": 1, "quote": "Risotto de hongos"}],
        }
    )


async def run(db_engine: AsyncEngine, statement: str, **params: object) -> None:
    async with db_engine.begin() as connection:
        await connection.execute(text(statement), params)


async def rows(db_engine: AsyncEngine, query: str) -> list[tuple[object, ...]]:
    async with db_engine.connect() as connection:
        return [tuple(row) for row in await connection.execute(text(query))]


@pytest.fixture
async def key(app: FastAPI, db_engine: AsyncEngine, embeddings: FakeEmbeddings) -> str:
    """La Terraza's widget, on at laterraza.co, on the left in terracotta: its
    owner on the owner list, a name and a greeting only in Spanish."""
    app.dependency_overrides[get_now] = lambda: NOW
    embeddings.query_vector = QUESTION
    async with db_engine.begin() as connection:
        seeded = await seed_passages(
            connection,
            "user_owner_a",
            [
                Passage("Risotto de hongos", vector(1.0)),
                Passage("Lasaña de berenjena", vector(0.0, 1.0)),
            ],
        )
    business = seeded.business_id
    await run(
        db_engine,
        "INSERT INTO channel_settings (business_id, widget_color, widget_position,"
        " allowed_origins) VALUES (:id, '#9a3412', 'left', ARRAY[:site])",
        id=business,
        site=SITE,
    )
    await run(
        db_engine,
        "INSERT INTO assistant_settings (business_id, name, greeting_es)"
        " VALUES (:id, 'La Terraza', '¡Hola! Pregúntame por la carta.')",
        id=business,
    )
    [(public_key,)] = await rows(db_engine, "SELECT public_key FROM businesses")
    return str(public_key)


async def frame(client: AsyncClient, key: str) -> Response:
    return await client.get(f"/visitor/widget/{key}/frame", headers=SERVER)


async def window(client: AsyncClient, key: str, site: str = SITE) -> Response:
    return await client.get(
        f"/visitor/widget/{key}", params={"locale": "es", "site": site}, headers=SERVER
    )


async def ask(client: AsyncClient, key: str, body: Mapping[str, object]) -> Response:
    return await client.post(f"/visitor/widget/{key}/questions", json=dict(body), headers=SERVER)


def embedded(key: str, site: str = SITE, issued_at: datetime = NOW) -> dict[str, object]:
    """A question from a window on `site`, as its page signed it."""
    return {**ASK, "embed_token": sign_embed_token(key, site, issued_at, SECRET).value}


async def test_the_frame_has_the_bubble_and_the_sites(client: AsyncClient, key: str) -> None:
    response = await frame(client, key)

    assert response.status_code == 200
    assert response.json() == {
        "name": "La Terraza",
        "color": "#9a3412",
        "position": "left",
        "allowed_origins": [SITE],
    }


@pytest.mark.parametrize(
    "statement",
    [
        pytest.param("UPDATE channel_settings SET widget_enabled = false", id="widget-off"),
        pytest.param("UPDATE channel_settings SET allowed_origins = '{}'", id="no-sites"),
        pytest.param("UPDATE assistant_settings SET name = NULL", id="no-name"),
        pytest.param(
            "UPDATE businesses SET owner_user_id = 'user_not_on_the_list'", id="owner-off-the-list"
        ),
        pytest.param(
            "INSERT INTO monthly_question_counts (business_id, period_start, period_end, questions)"
            f" SELECT id, '2026-11-01T00:00Z', '2026-12-01T00:00Z', {TEST_MONTHLY_QUESTION_LIMIT}"
            " FROM businesses",
            id="month-used-up",
        ),
    ],
)
async def test_a_widget_that_cant_answer_says_so_and_nothing_more(
    client: AsyncClient, db_engine: AsyncEngine, llm: FakeLlm, key: str, statement: str
) -> None:
    await run(db_engine, statement)

    responses = [
        await frame(client, key),
        await window(client, key),
        await ask(client, key, embedded(key)),
    ]

    # The same for every reason: the loader shows no bubble (ADR 0008).
    assert [response.status_code for response in responses] == [403, 403, 403]
    assert {response.json()["error"]["code"] for response in responses} == {"CHAT_NOT_AVAILABLE"}
    assert llm.calls == []


@pytest.mark.usefixtures("key")
async def test_an_unknown_key_is_not_found(client: AsyncClient) -> None:
    unknown = "pk_00000000000000000000"

    responses = [await frame(client, unknown), await window(client, unknown)]

    assert [response.status_code for response in responses] == [404, 404]
    assert {response.json()["error"]["code"] for response in responses} == {"WIDGET_NOT_FOUND"}


async def test_the_window_gets_its_page_and_an_embed_token_for_its_site(
    client: AsyncClient, key: str
) -> None:
    response = await window(client, key)

    assert response.status_code == 200
    body = response.json()
    token = read_embed_token(body.pop("embed_token"), SECRET, NOW)
    assert token is not None
    assert (token.public_key, token.site) == (key, SITE)
    assert body == {
        "name": "La Terraza",
        "greeting": "¡Hola! Pregúntame por la carta.",
        "suggested_questions": [],
        "contact": None,
        "logo": None,
        "color": "#9a3412",
        "embed_token_expires_at": "2026-11-18T03:00:00Z",
    }


async def test_a_site_off_the_list_gets_no_window(client: AsyncClient, key: str) -> None:
    response = await window(client, key, "https://otro.co")

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "SITE_NOT_ALLOWED"


async def test_answers_in_the_widget_channel_and_counts_the_month(
    client: AsyncClient, db_engine: AsyncEngine, llm: FakeLlm, key: str
) -> None:
    llm.with_documents_replies = [reply()]
    embed_token = (await window(client, key)).json()["embed_token"]

    response = await ask(client, key, {**ASK, "embed_token": embed_token})

    assert response.status_code == 200
    assert response.json()["answer"] == "Sí, risotto de hongos."
    assert response.json()["visitor_token"].startswith("v1.")
    assert await rows(db_engine, "SELECT channel FROM conversations") == [("widget",)]
    assert await rows(db_engine, "SELECT questions FROM monthly_question_counts") == [(1,)]


def altered(token: str) -> str:
    last = token[-1]
    return token[:-1] + ("A" if last != "A" else "B")


@pytest.mark.parametrize(
    "case", ["altered", "expired", "another-widget", "a-visitor-token", "garbage"]
)
async def test_a_question_without_a_valid_embed_token_is_refused_and_not_counted(
    client: AsyncClient, db_engine: AsyncEngine, llm: FakeLlm, key: str, case: str
) -> None:
    tokens = {
        "altered": altered(sign_embed_token(key, SITE, NOW, SECRET).value),
        "expired": sign_embed_token(key, SITE, NOW - timedelta(hours=12), SECRET).value,
        "another-widget": sign_embed_token("pk_ffffffffffffffffffff", SITE, NOW, SECRET).value,
        "a-visitor-token": sign_visitor_token("visitor-1", NOW, SECRET).value,
        "garbage": "not-a-token",
    }

    response = await ask(client, key, {**ASK, "embed_token": tokens[case]})

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "EMBED_TOKEN_EXPIRED"
    assert llm.calls == []
    assert await rows(db_engine, "SELECT count(*) FROM messages") == [(0,)]
    assert await rows(db_engine, "SELECT count(*) FROM monthly_question_counts") == [(0,)]


async def test_a_site_removed_while_the_window_is_open_is_refused_and_not_counted(
    client: AsyncClient, db_engine: AsyncEngine, llm: FakeLlm, key: str
) -> None:
    embed_token = (await window(client, key)).json()["embed_token"]
    await run(db_engine, "UPDATE channel_settings SET allowed_origins = ARRAY['https://otro.co']")

    response = await ask(client, key, {**ASK, "embed_token": embed_token})

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "SITE_NOT_ALLOWED"
    assert llm.calls == []
    assert await rows(db_engine, "SELECT count(*) FROM monthly_question_counts") == [(0,)]


@pytest.mark.usefixtures("key")
async def test_questions_to_unknown_keys_meet_the_spam_guard_too(client: AsyncClient) -> None:
    # Without a visitor token, each one is a new visitor: only the IP's own
    # limit stops them, counted together under widget:unknown.
    statuses = [
        (await ask(client, f"pk_{n:020x}", embedded(f"pk_{n:020x}"))).status_code for n in range(31)
    ]

    assert statuses == [404] * 30 + [429]


async def test_a_link_chat_cant_be_continued_from_the_widget(
    client: AsyncClient, db_engine: AsyncEngine, llm: FakeLlm, key: str
) -> None:
    llm.with_documents_replies = [reply()]
    await run(
        db_engine,
        "INSERT INTO conversations (business_id, channel) SELECT id, 'link' FROM businesses",
    )
    [(link_chat,)] = await rows(db_engine, "SELECT id FROM conversations")
    assert isinstance(link_chat, UUID)

    response = await ask(client, key, {**embedded(key), "conversation_id": str(link_chat)})

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "CONVERSATION_NOT_FOUND"


async def test_only_askits_server_can_call_the_widget(client: AsyncClient, key: str) -> None:
    responses = [
        await client.get(f"/visitor/widget/{key}/frame"),
        await client.get(f"/visitor/widget/{key}", params={"locale": "es", "site": SITE}),
        await client.post(f"/visitor/widget/{key}/questions", json=embedded(key)),
    ]

    assert [response.status_code for response in responses] == [401, 401, 401]
