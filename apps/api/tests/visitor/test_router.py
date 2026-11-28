"""A business's public link through the API (plan, 8.2c; ADR 0008): only
askit.site's server calls it, with the internal secret and the visitor's IP.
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

from askit_api.core.config import get_settings
from askit_api.core.db import create_session_factory
from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.email.limit_warning import LIMIT_WARNING
from askit_api.limits.dependencies import get_email_sender, get_now
from askit_api.llm.base import LlmError
from askit_api.suggestions import repository as suggestions_repository
from askit_api.uncovered.constants import LOCK_KEY_PREFIX
from askit_api.visitor.router import get_link_rate_limiter
from tests.billing.seed import PERIOD_END, PERIOD_START, seed_subscription
from tests.conftest import (
    INTERNAL_SECRET,
    TEST_APP_DATABASE_URL,
    TEST_MONTHLY_QUESTION_LIMIT,
    FakeEmail,
    FakeEmbeddings,
    FakeLlm,
    make_settings,
)
from tests.retrieval.seed import QUESTION, Passage, seed_passages, vector
from tests.suggestions.seed import seed_suggestions
from tests.uncovered.seed import Asked, add_group

pytestmark = pytest.mark.db

ASK = {"question": "¿Tienen opciones vegetarianas?", "locale": "es"}
# 15:00 UTC on 2026-11-17: the month runs until 2026-12-01.
NOW = datetime(2026, 11, 17, 15, 0, tzinfo=UTC)
# Points away from every passage: no similarity reaches the threshold.
UNRELATED = vector(0.0, 0.0, 0.0, 1.0)
CHANNEL_SENTENCE = "Te recomiendo contactar a La Esquina por WhatsApp al +57 300 000 0000."


def server(ip: str = "203.0.113.7") -> dict[str, str]:
    """A visitor's request, as askit.site's server forwards it."""
    return {"X-Internal-Secret": INTERNAL_SECRET, "X-Client-IP": ip}


def reply(*, answerable: bool = True) -> str:
    return json.dumps(
        {
            "language": "es",
            "answerable": answerable,
            "off_topic": False,
            "answer": "Sí, risotto de hongos." if answerable else "",
            "citations": [{"passage": 1, "quote": "Risotto de hongos"}] if answerable else [],
        }
    )


async def page(client: AsyncClient, slug: str = "la-esquina", locale: str = "es") -> Response:
    return await client.get(f"/visitor/link/{slug}", params={"locale": locale}, headers=server())


async def ask(
    client: AsyncClient,
    body: Mapping[str, object] = ASK,
    *,
    slug: str = "la-esquina",
    ip: str = "203.0.113.7",
) -> Response:
    return await client.post(f"/visitor/link/{slug}/questions", json=dict(body), headers=server(ip))


async def run(db_engine: AsyncEngine, statement: str, **params: object) -> None:
    async with db_engine.begin() as connection:
        await connection.execute(text(statement), params)


async def rows(db_engine: AsyncEngine, query: str) -> list[tuple[object, ...]]:
    async with db_engine.connect() as connection:
        return [tuple(row) for row in await connection.execute(text(query))]


@pytest.fixture
def clock(app: FastAPI) -> None:
    app.dependency_overrides[get_now] = lambda: NOW


@pytest.fixture
async def esquina(db_engine: AsyncEngine, embeddings: FakeEmbeddings, clock: None) -> UUID:
    """La Esquina, with its link on: its owner a comp account, a name, a
    greeting only in Spanish, a WhatsApp channel and a question of its own."""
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
        db_engine, "UPDATE businesses SET public_slug = 'la-esquina' WHERE id = :id", id=business
    )
    await run(
        db_engine,
        "INSERT INTO channel_settings (business_id, link_enabled) VALUES (:id, true)",
        id=business,
    )
    await run(
        db_engine,
        "INSERT INTO assistant_settings (business_id, name, greeting_es, contact_kind,"
        " contact_value, suggested_questions) VALUES (:id, 'La Esquina',"
        " '¡Hola! Pregúntame por la carta.', 'whatsapp', '+57 300 000 0000',"
        " CAST(:questions AS jsonb))",
        id=business,
        questions=json.dumps([{"en": "Do you open on Sundays?", "es": "¿Abren los domingos?"}]),
    )
    return business


@pytest.mark.usefixtures("esquina")
async def test_the_page_shows_its_business_in_the_pages_language(client: AsyncClient) -> None:
    spanish = await page(client, locale="es")
    english = await page(client, locale="en")

    assert spanish.json() == {
        "name": "La Esquina",
        "greeting": "¡Hola! Pregúntame por la carta.",
        "suggested_questions": ["¿Abren los domingos?"],
        "contact": {"kind": "whatsapp", "value": "+57 300 000 0000"},
        "logo": None,
        "color": "#c7f33c",
    }
    # Without an English greeting, the Spanish one shows (plan, 5.6).
    assert (english.json()["greeting"], english.json()["suggested_questions"]) == (
        "¡Hola! Pregúntame por la carta.",
        ["Do you open on Sundays?"],
    )


async def test_the_page_shows_the_business_logo_and_color(
    client: AsyncClient, esquina: UUID, db_engine: AsyncEngine
) -> None:
    await run(db_engine, "UPDATE channel_settings SET widget_color = '#9a3412'")
    await run(
        db_engine,
        "INSERT INTO widget_logos (business_id, content_type, image, digest)"
        " VALUES (:id, 'image/png', '\\x89504e47'::bytea, :digest)",
        id=esquina,
        digest="d" * 64,
    )
    [(key,)] = await rows(db_engine, "SELECT public_key FROM businesses")

    body = (await page(client)).json()

    assert (body["logo"], body["color"]) == ({"public_key": key, "version": "d" * 64}, "#9a3412")


async def test_the_page_shows_askits_stored_questions_and_never_writes_them(
    client: AsyncClient, esquina: UUID, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    await run(db_engine, "UPDATE assistant_settings SET suggested_questions = NULL")
    before = (await page(client)).json()["suggested_questions"]
    async with create_session_factory(db_engine)() as session:
        fingerprint = await suggestions_repository.passages_fingerprint(session, esquina)
    assert fingerprint is not None
    async with db_engine.begin() as connection:
        await seed_suggestions(
            connection,
            esquina,
            fingerprint=fingerprint,
            questions=[{"en": "Do you have a terrace?", "es": "¿Tienen terraza?"}],
        )

    after = (await page(client)).json()["suggested_questions"]

    assert (before, after) == ([], ["¿Tienen terraza?"])
    assert llm.calls == []


@pytest.mark.usefixtures("esquina")
async def test_an_unknown_address_is_not_found(client: AsyncClient) -> None:
    response = await page(client, slug="nadie-aqui")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "LINK_NOT_FOUND"


@pytest.mark.parametrize(
    "statement",
    [
        pytest.param("UPDATE channel_settings SET link_enabled = false", id="link-off"),
        pytest.param("UPDATE assistant_settings SET name = NULL", id="no-name"),
        pytest.param(
            "UPDATE businesses SET owner_user_id = 'user_never_paid'", id="owner-without-access"
        ),
        pytest.param(
            "INSERT INTO monthly_question_counts (business_id, period_start, period_end, questions)"
            f" SELECT id, '2026-11-01T00:00Z', '2026-12-01T00:00Z', {TEST_MONTHLY_QUESTION_LIMIT}"
            " FROM businesses",
            id="month-used-up",
        ),
    ],
)
@pytest.mark.usefixtures("esquina")
async def test_a_link_that_cant_answer_says_so_and_nothing_more(
    client: AsyncClient, db_engine: AsyncEngine, llm: FakeLlm, statement: str
) -> None:
    await run(db_engine, statement)

    loaded = await page(client)
    asked = await ask(client)

    # The same for every reason, without the business's name or channel (design 2e).
    assert loaded.status_code == asked.status_code == 403
    assert loaded.json() == asked.json() == {"error": {"code": "CHAT_NOT_AVAILABLE", "params": {}}}
    assert llm.calls == []
    assert await rows(db_engine, "SELECT count(*) FROM messages") == [(0,)]


async def test_a_subscribers_link_answers_and_counts_by_polars_period(
    client: AsyncClient, esquina: UUID, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [reply()]
    await run(db_engine, "UPDATE businesses SET owner_user_id = 'user_subscriber'")
    async with db_engine.begin() as connection:
        await seed_subscription(connection, "user_subscriber")

    response = await ask(client)

    assert response.status_code == 200
    assert await rows(
        db_engine, "SELECT period_start, period_end, questions FROM monthly_question_counts"
    ) == [(PERIOD_START, PERIOD_END, 1)]


@pytest.mark.parametrize(
    ("status", "ended_at"),
    [
        pytest.param("canceled", NOW - timedelta(days=1), id="plan-ended"),
        pytest.param("unpaid", None, id="renewal-unpaid"),
    ],
)
@pytest.mark.usefixtures("esquina")
async def test_a_link_whose_owner_lost_access_doesnt_answer(
    client: AsyncClient, db_engine: AsyncEngine, status: str, ended_at: datetime | None
) -> None:
    await run(db_engine, "UPDATE businesses SET owner_user_id = 'user_subscriber'")
    async with db_engine.begin() as connection:
        await seed_subscription(connection, "user_subscriber", status=status, ended_at=ended_at)

    loaded = await page(client)
    asked = await ask(client)

    assert loaded.status_code == asked.status_code == 403
    assert asked.json()["error"]["code"] == "CHAT_NOT_AVAILABLE"


@pytest.mark.usefixtures("esquina")
async def test_only_askits_server_can_call_the_link(client: AsyncClient) -> None:
    loaded = await client.get("/visitor/link/la-esquina", params={"locale": "es"})
    asked = await client.post("/visitor/link/la-esquina/questions", json=ASK)

    assert (loaded.status_code, asked.status_code) == (401, 401)


async def test_answers_in_the_link_channel_and_gives_a_new_visitor_a_token(
    client: AsyncClient, esquina: UUID, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [reply()]

    response = await ask(client)

    assert response.status_code == 200
    body = response.json()
    assert (body["answerable"], body["answer"]) == (True, "Sí, risotto de hongos.")
    assert [passage["cited"] for passage in body["passages"]] == [True, False]
    assert "relevance" not in body["passages"][0]
    assert body["visitor_token"].startswith("v1.")
    assert body["visitor_token_expires_at"] == "2026-11-18T15:00:00Z"
    assert await rows(db_engine, "SELECT business_id, channel FROM conversations") == [
        (esquina, "link")
    ]


@pytest.mark.usefixtures("esquina")
async def test_a_visitor_keeps_their_token_and_their_chat(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [reply(), reply()]
    first = (await ask(client)).json()

    again = {
        **ASK,
        "question": "¿Y la lasaña?",
        "conversation_id": first["conversation_id"],
        "visitor_token": first["visitor_token"],
    }
    second = (await ask(client, again)).json()

    assert second["conversation_id"] == first["conversation_id"]
    assert second["visitor_token"] == first["visitor_token"]
    assert await rows(db_engine, "SELECT count(*) FROM messages") == [(2,)]


@pytest.mark.usefixtures("esquina")
async def test_a_token_the_api_didnt_sign_is_replaced(client: AsyncClient, llm: FakeLlm) -> None:
    llm.with_documents_replies = [reply()]
    forged = "v1.someone-else.1763391600.c2lnbmF0dXJl"

    body = (await ask(client, {**ASK, "visitor_token": forged})).json()

    assert body["visitor_token"] != forged
    assert body["visitor_token"].startswith("v1.")


@pytest.mark.usefixtures("esquina")
async def test_every_reply_counts_toward_the_month_up_to_its_limit(
    client: AsyncClient, embeddings: FakeEmbeddings, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [reply()] * TEST_MONTHLY_QUESTION_LIMIT
    for n in range(TEST_MONTHLY_QUESTION_LIMIT - 1):
        assert (await ask(client, {**ASK, "question": f"Pregunta {n}"})).status_code == 200
    # A refusal counts like an answer.
    embeddings.query_vector = UNRELATED
    assert (await ask(client, {**ASK, "question": "¿Me cuentas un chiste?"})).status_code == 200

    over = await ask(client, {**ASK, "question": "¿Una más?"})

    assert over.status_code == 403
    assert over.json()["error"]["code"] == "CHAT_NOT_AVAILABLE"
    assert await rows(db_engine, "SELECT questions FROM monthly_question_counts") == [
        (TEST_MONTHLY_QUESTION_LIMIT,)
    ]


@pytest.mark.usefixtures("esquina")
async def test_a_failure_on_askits_side_gives_the_months_question_back(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.error = LlmError("status 500")

    response = await ask(client)

    assert response.status_code == 500
    assert await rows(db_engine, "SELECT questions FROM monthly_question_counts") == [(0,)]
    assert await rows(db_engine, "SELECT count(*) FROM messages") == [(0,)]


@pytest.fixture
def email(app: FastAPI) -> FakeEmail:
    """Resend, for the limit warnings (plan, 8.6b)."""
    fake = FakeEmail()
    app.dependency_overrides[get_email_sender] = lambda: fake
    return fake


async def store_owner_email(db_engine: AsyncEngine, locale: str) -> None:
    await run(
        db_engine,
        "INSERT INTO accounts (user_id, email, locale) VALUES ('user_owner_a', :email, :locale)",
        email="dueno@example.com",
        locale=locale,
    )


@pytest.mark.usefixtures("esquina")
async def test_the_80_and_the_100_go_once_each_after_their_answers_in_the_owner_s_language(
    app: FastAPI, client: AsyncClient, llm: FakeLlm, email: FakeEmail, db_engine: AsyncEngine
) -> None:
    settings = make_settings(TEST_APP_DATABASE_URL).model_copy(update={"monthly_question_limit": 5})
    app.dependency_overrides[get_settings] = lambda: settings
    await store_owner_email(db_engine, "en")
    llm.with_documents_replies = [reply()] * 5

    subjects = []
    for n in range(5):
        assert (await ask(client, {**ASK, "question": f"Pregunta {n}"})).status_code == 200
        subjects.append([message.subject for message in email.sent])
    assert (await ask(client, {**ASK, "question": "¿Una más?"})).status_code == 403

    near, reached = LIMIT_WARNING["en"].near.subject, LIMIT_WARNING["en"].reached.subject
    assert subjects == [[], [], [], [near], [near, reached.format(limit="5")]]
    assert len(email.sent) == 2


@pytest.mark.usefixtures("esquina")
async def test_a_question_given_back_at_the_limit_sends_no_warning(
    client: AsyncClient, llm: FakeLlm, email: FakeEmail, db_engine: AsyncEngine
) -> None:
    await store_owner_email(db_engine, "es")
    llm.with_documents_replies = [reply()] * (TEST_MONTHLY_QUESTION_LIMIT - 1)
    for n in range(TEST_MONTHLY_QUESTION_LIMIT - 1):
        assert (await ask(client, {**ASK, "question": f"Pregunta {n}"})).status_code == 200
    llm.error = LlmError("status 500")

    assert (await ask(client, {**ASK, "question": "¿La última?"})).status_code == 500

    assert email.sent == []
    assert await rows(
        db_engine, "SELECT questions, limit_100_notified_at FROM monthly_question_counts"
    ) == [(TEST_MONTHLY_QUESTION_LIMIT - 1, None)]


@pytest.mark.usefixtures("esquina")
async def test_without_resend_s_key_the_link_answers_and_nothing_is_claimed(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    await store_owner_email(db_engine, "es")
    llm.with_documents_replies = [reply()] * TEST_MONTHLY_QUESTION_LIMIT

    for n in range(TEST_MONTHLY_QUESTION_LIMIT):
        assert (await ask(client, {**ASK, "question": f"Pregunta {n}"})).status_code == 200

    assert await rows(
        db_engine, "SELECT limit_80_notified_at, limit_100_notified_at FROM monthly_question_counts"
    ) == [(None, None)]


@pytest.mark.usefixtures("esquina")
async def test_the_third_identical_question_is_spam_not_stored_and_not_counted(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [reply(), reply()]
    token = (await ask(client)).json()["visitor_token"]
    await ask(client, {**ASK, "visitor_token": token})

    blocked = await ask(client, {**ASK, "visitor_token": token})

    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "SPAM_BLOCKED"
    assert await rows(db_engine, "SELECT count(*) FROM messages") == [(2,)]
    assert await rows(db_engine, "SELECT questions FROM monthly_question_counts") == [(2,)]


@pytest.mark.usefixtures("esquina")
async def test_questions_to_unknown_addresses_meet_the_spam_guard_too(client: AsyncClient) -> None:
    # Without a token, each one is a new visitor: only the IP's own limit stops them.
    statuses = [(await ask(client, slug=f"nadie-{n}")).status_code for n in range(31)]

    assert statuses == [404] * 30 + [429]


@pytest.mark.usefixtures("esquina")
async def test_the_ip_backup_stops_a_connection_on_one_business(
    app: FastAPI, client: AsyncClient, llm: FakeLlm
) -> None:
    limiter = SlidingWindowRateLimiter(2, timedelta(hours=1))
    app.dependency_overrides[get_link_rate_limiter] = lambda: limiter
    llm.with_documents_replies = [reply()] * 3
    for n in range(2):
        assert (await ask(client, {**ASK, "question": f"Pregunta {n}"})).status_code == 200

    blocked = await ask(client, {**ASK, "question": "Pregunta 2"})
    elsewhere = await ask(client, {**ASK, "question": "Pregunta 3"}, ip="198.51.100.4")

    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "RATE_LIMITED"
    assert elsewhere.status_code == 200


async def test_a_demo_chat_cant_be_continued_from_the_link(
    client: AsyncClient, esquina: UUID, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        demo_chat = await connection.scalar(
            text(
                "INSERT INTO conversations (business_id, channel) VALUES (:id, 'demo') RETURNING id"
            ),
            {"id": esquina},
        )

    response = await ask(client, {**ASK, "conversation_id": str(demo_chat)})

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "CONVERSATION_NOT_FOUND"
    assert await rows(db_engine, "SELECT count(*) FROM monthly_question_counts") == [(0,)]


@pytest.mark.usefixtures("esquina")
async def test_a_refusal_on_the_link_becomes_an_uncovered_question(
    client: AsyncClient, embeddings: FakeEmbeddings, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [reply()]
    assert (await ask(client)).status_code == 200
    embeddings.query_vector = UNRELATED

    assert (await ask(client, {**ASK, "question": "¿Me cuentas un chiste?"})).status_code == 200

    # The answer isn't recorded; the refusal is, in the link's channel.
    assert await rows(
        db_engine,
        "SELECT m.question, q.channel, q.refusal_reason, g.detected_kind"
        " FROM uncovered_questions q JOIN messages m ON m.id = q.message_id"
        " JOIN uncovered_groups g ON g.id = q.group_id",
    ) == [("¿Me cuentas un chiste?", "link", "BELOW_THRESHOLD", "off_topic")]


async def test_link_answers_resolve_the_group_they_re_near_then_add_it_hits(
    client: AsyncClient, llm: FakeLlm, esquina: UUID, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        # 0.894 with the question: at or above the cut.
        await add_group(
            connection, esquina, [Asked("¿Tienen platos vegetarianos?", NOW - timedelta(days=1))]
        )
    llm.with_documents_replies = [reply(), reply()]
    query = "SELECT status, resolved_by, hits_since_resolved FROM uncovered_groups"

    assert (await ask(client)).status_code == 200
    resolved = await rows(db_engine, query)
    assert (await ask(client, {**ASK, "question": "¿Hay platos sin carne?"})).status_code == 200

    assert resolved == [("resolved", "answer", 0)]
    assert await rows(db_engine, query) == [("resolved", "answer", 1)]


async def test_a_recording_that_cant_get_its_lock_leaves_the_reply_and_the_count(
    client: AsyncClient, embeddings: FakeEmbeddings, esquina: UUID, db_engine: AsyncEngine
) -> None:
    embeddings.query_vector = UNRELATED
    async with db_engine.connect() as holder:
        await holder.execute(
            text("SELECT pg_advisory_lock(hashtextextended(:key, 0))"),
            {"key": f"{LOCK_KEY_PREFIX}{esquina}"},
        )
        response = await ask(client, {**ASK, "question": "¿Me cuentas un chiste?"})
        await holder.execute(text("SELECT pg_advisory_unlock_all()"))

    assert response.status_code == 200
    assert response.json()["refusal_kind"] == "off_topic"
    assert await rows(db_engine, "SELECT questions FROM monthly_question_counts") == [(1,)]
    assert await rows(db_engine, "SELECT count(*) FROM messages") == [(1,)]
    assert await rows(db_engine, "SELECT count(*) FROM uncovered_questions") == [(0,)]


@pytest.mark.usefixtures("esquina")
async def test_a_question_the_documents_dont_answer_ends_with_the_channel(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [reply(answerable=False)]

    body = (await ask(client, {**ASK, "question": "¿Tienen parqueadero?"})).json()

    assert (body["answerable"], body["refusal_kind"]) == (False, "not_documented")
    assert body["answer"].endswith(CHANNEL_SENTENCE)
