"""The Assistant's settings through the API: askit_app with Row-Level Security."""

import logging
from typing import Any

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from tests.conftest import bearer

# db_engine empties the tables before each test.
pytestmark = [pytest.mark.db, pytest.mark.usefixtures("db_engine")]

# Any: a request body is free-form JSON.
TERRAZA: dict[str, Any] = {
    "name": "La Terraza",
    "greeting_en": "Hi! Ask me about our menu.",
    "greeting_es": "¡Hola! Pregúntame por la carta.",
    "contact": {"kind": "whatsapp", "value": "+57 300 000 0000"},
}
QUESTIONS = "suggested_questions"
UNNAMED_REPLIES = {
    "en": {
        "not_documented": "That's not in my database.",
        "off_topic": "I can only answer with this business's information, and that isn't in it.",
    },
    "es": {
        "not_documented": "Eso no está en mi base de datos.",
        "off_topic": (
            "Solo puedo responder con la información de este negocio, y eso no aparece en ella."
        ),
    },
}


async def test_starts_with_nothing_written_and_the_generic_replies(client: AsyncClient) -> None:
    response = await client.get("/assistant", headers=bearer())

    assert response.status_code == 200
    assert response.json() == {
        "name": None,
        "greeting_en": None,
        "greeting_es": None,
        "contact": None,
        "suggested_questions": None,
        "replies": UNNAMED_REPLIES,
    }


async def test_saves_what_the_owner_wrote_and_the_replies_take_it(client: AsyncClient) -> None:
    saved = await client.put("/assistant", json=TERRAZA, headers=bearer())
    read = await client.get("/assistant", headers=bearer())

    assert saved.status_code == 200
    assert saved.json() == read.json()
    body = read.json()
    assert {key: body[key] for key in TERRAZA} == TERRAZA
    assert body["replies"] == {
        "en": {
            "not_documented": "That's not in my database. I recommend contacting La Terraza"
            " on WhatsApp at +57 300 000 0000.",
            "off_topic": "I can only answer with La Terraza's information, and that isn't in it.",
        },
        "es": {
            "not_documented": "Eso no está en mi base de datos. Te recomiendo contactar a"
            " La Terraza por WhatsApp al +57 300 000 0000.",
            "off_topic": (
                "Solo puedo responder con la información de La Terraza, y eso no aparece en ella."
            ),
        },
    }


async def test_texts_are_trimmed_and_a_blank_one_is_saved_as_null(client: AsyncClient) -> None:
    changes = TERRAZA | {
        "name": "  La Terraza  ",
        "greeting_en": "   ",
        "contact": {"kind": "email", "value": " hola@laterraza.example "},
    }

    body = (await client.put("/assistant", json=changes, headers=bearer())).json()

    assert body["name"] == "La Terraza"
    assert body["greeting_en"] is None
    assert body["contact"] == {"kind": "email", "value": "hola@laterraza.example"}


async def test_a_save_replaces_what_was_there(client: AsyncClient) -> None:
    await client.put("/assistant", json=TERRAZA, headers=bearer())
    changes = TERRAZA | {"greeting_es": None, "contact": None}

    await client.put("/assistant", json=changes, headers=bearer())
    body = (await client.get("/assistant", headers=bearer())).json()

    assert (body["greeting_es"], body["contact"]) == (None, None)
    assert body["replies"]["es"]["not_documented"] == "Eso no está en mi base de datos."


async def test_saves_the_owner_questions_until_they_change_them(client: AsyncClient) -> None:
    questions = [
        {"en": "Do you have a kids' menu?", "es": " ¿Tienen menú infantil? "},
        {"es": "¿Hay música en vivo?"},
    ]
    saved = await client.put(
        "/assistant", json=TERRAZA | {"suggested_questions": questions}, headers=bearer()
    )
    # Left out, they stay as they are.
    kept = await client.put("/assistant", json=TERRAZA, headers=bearer())
    askits = await client.put(
        "/assistant", json=TERRAZA | {"suggested_questions": None}, headers=bearer()
    )
    none = await client.put(
        "/assistant", json=TERRAZA | {"suggested_questions": []}, headers=bearer()
    )

    assert saved.json()["suggested_questions"] == [
        {"en": "Do you have a kids' menu?", "es": "¿Tienen menú infantil?"},
        {"en": None, "es": "¿Hay música en vivo?"},
    ]
    assert kept.json()["suggested_questions"] == saved.json()["suggested_questions"]
    assert askits.json()["suggested_questions"] is None
    assert none.json()["suggested_questions"] == []


async def test_each_owner_saves_only_their_own_business(client: AsyncClient) -> None:
    await client.put("/assistant", json=TERRAZA, headers=bearer("user_owner_a"))

    other = (await client.get("/assistant", headers=bearer("user_owner_b"))).json()

    assert other["name"] is None
    assert other["replies"] == UNNAMED_REPLIES


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"name": "a" * 61}, "name"),
        ({"name": "La\nTerraza"}, "name"),
        ({"name": "La \u202eazarreT"}, "name"),
        ({"name": "La\u200bTerraza"}, "name"),
        ({"greeting_es": "a" * 301}, "greeting_es"),
        ({"greeting_en": "Hi!\tWelcome."}, "greeting_en"),
        ({"contact": {"kind": "whatsapp", "value": "300 000 0000"}}, "contact"),
        ({"contact": {"kind": "phone", "value": "   "}}, "contact"),
        ({"contact": {"kind": "email", "value": "hola@"}}, "contact"),
        ({"contact": {"kind": "url", "value": "laterraza.example"}}, "contact"),
        (
            {"contact": {"kind": "url", "value": "https://laterraza.example/" + "a" * 200}},
            "contact",
        ),
        ({"suggested_questions": [{"en": f"Question {n}?"} for n in range(5)]}, QUESTIONS),
        ({"suggested_questions": [{"en": "a" * 81}]}, QUESTIONS),
        ({"suggested_questions": [{"es": "¿Abren\nhoy?"}]}, QUESTIONS),
        ({"suggested_questions": [{"en": "   ", "es": None}]}, QUESTIONS),
        # The same once the English visitor sees the Spanish one.
        ({"suggested_questions": [{"en": "¿Horario?"}, {"es": "¿horario?"}]}, QUESTIONS),
    ],
)
async def test_rejects_what_cant_be_saved_naming_only_the_field(
    client: AsyncClient, db_engine: AsyncEngine, changes: dict[str, Any], field: str
) -> None:
    response = await client.put("/assistant", json=TERRAZA | changes, headers=bearer())

    assert response.status_code == 422
    assert response.json() == {"error": {"code": "VALIDATION_ERROR", "params": {"fields": [field]}}}
    async with db_engine.connect() as connection:
        assert await connection.scalar(text("SELECT count(*) FROM assistant_settings")) == 0


async def test_every_field_is_sent_even_when_empty(client: AsyncClient) -> None:
    response = await client.put("/assistant", json={"name": "La Terraza"}, headers=bearer())

    assert response.status_code == 422
    assert response.json()["error"]["params"]["fields"] == ["contact", "greeting_en", "greeting_es"]


async def test_the_logs_never_hold_what_the_owner_wrote(
    client: AsyncClient, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Migrating the test database runs Alembic's fileConfig in this process,
    # which disables every logger that already exists, this one included.
    monkeypatch.setattr(logging.getLogger("askit_api.assistant.service"), "disabled", False)
    caplog.set_level(logging.INFO)

    await client.put("/assistant", json=TERRAZA, headers=bearer())

    assert "assistant_saved" in caplog.text
    for written in ("La Terraza", "+57 300 000 0000", "Pregúntame"):
        assert written not in caplog.text


async def test_needs_a_session(client: AsyncClient) -> None:
    assert (await client.get("/assistant")).status_code == 401
    assert (await client.put("/assistant", json=TERRAZA)).status_code == 401
