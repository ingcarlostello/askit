"""Suggested questions through the API: askit_app with Row-Level Security, a
fake for DeepSeek."""

import json
from uuid import UUID

import pytest
from httpx import AsyncClient, Response
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.core.db import create_session_factory
from askit_api.llm.base import LlmError
from askit_api.prompts.loader import load_prompt
from askit_api.suggestions import repository
from askit_api.suggestions.constants import SUGGESTIONS_PROMPT
from tests.conftest import FakeLlm, bearer
from tests.suggestions.seed import seed_business, seed_document, seed_suggestions

pytestmark = pytest.mark.db

TERRAZA = [
    "Abrimos de martes a domingo, de 12:00 a 23:00.",
    "Aceptamos mascotas en la terraza.",
]
SUNDAYS = (1, "Do you open on Sundays?", "¿Abren los domingos?")
DOGS = (2, "Can I bring my dog?", "¿Puedo ir con mi perro?")
# A stored set the owner must not see: another business's, or an older prompt's.
PARKING = {"en": "Is there parking?", "es": "¿Hay parqueadero?"}


def reply(*questions: tuple[int, str, str]) -> str:
    return json.dumps(
        {"questions": [{"passage": number, "en": en, "es": es} for number, en, es in questions]}
    )


async def suggested(client: AsyncClient, locale: str = "es") -> Response:
    return await client.get("/suggested-questions", params={"locale": locale}, headers=bearer())


async def current_fingerprint(db_engine: AsyncEngine, business_id: UUID) -> str:
    async with create_session_factory(db_engine)() as session:
        fingerprint = await repository.passages_fingerprint(session, business_id)
    assert fingerprint is not None
    return fingerprint


async def stored_sets(db_engine: AsyncEngine) -> list[dict[str, object]]:
    async with db_engine.connect() as connection:
        rows = await connection.execute(
            text(
                "SELECT questions, model, prompt_version, llm_calls, input_tokens,"
                " cost_micro_usd FROM suggested_questions ORDER BY created_at"
            )
        )
        return [dict(row._mapping) for row in rows]


@pytest.fixture
async def terraza(db_engine: AsyncEngine) -> UUID:
    """The signed-in owner's business, with one ready document."""
    async with db_engine.begin() as connection:
        business_id = await seed_business(connection, "user_owner_a")
        await seed_document(connection, business_id, "carta.md", TERRAZA)
    return business_id


@pytest.mark.usefixtures("terraza")
async def test_writes_them_from_the_passages_the_first_time(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = [reply(SUNDAYS, DOGS)]

    response = await suggested(client)

    assert response.status_code == 200
    assert response.json() == {"questions": ["¿Abren los domingos?", "¿Puedo ir con mi perro?"]}
    system, user = llm.calls[0]
    assert system == load_prompt(SUGGESTIONS_PROMPT)
    assert user.startswith(f'<passage number="1" source="carta.md">\n{TERRAZA[0]}\n</passage>')
    [stored] = await stored_sets(db_engine)
    assert stored["questions"] == [
        {"en": "Do you open on Sundays?", "es": "¿Abren los domingos?"},
        {"en": "Can I bring my dog?", "es": "¿Puedo ir con mi perro?"},
    ]
    assert (stored["model"], stored["prompt_version"], stored["llm_calls"]) == (
        "deepseek-flash",
        SUGGESTIONS_PROMPT,
        1,
    )
    assert stored["input_tokens"] == 1000
    assert isinstance(stored["cost_micro_usd"], int)
    assert stored["cost_micro_usd"] > 0


@pytest.mark.usefixtures("terraza")
async def test_reuses_them_in_either_language_while_the_passages_stay(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [reply(SUNDAYS)]

    spanish = (await suggested(client, "es")).json()
    english = (await suggested(client, "en")).json()

    assert spanish == {"questions": ["¿Abren los domingos?"]}
    assert english == {"questions": ["Do you open on Sundays?"]}
    assert len(llm.calls) == 1


async def test_writes_them_again_once_the_passages_change(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine, terraza: UUID
) -> None:
    llm.with_documents_replies = [reply(SUNDAYS), reply(DOGS)]
    first = (await suggested(client)).json()
    async with db_engine.begin() as connection:
        await seed_document(connection, terraza, "reglas.md", ["Se permiten perros pequeños."])

    second = (await suggested(client)).json()

    assert first == {"questions": ["¿Abren los domingos?"]}
    assert second == {"questions": ["¿Puedo ir con mi perro?"]}
    assert len(llm.calls) == 2
    assert "Se permiten perros pequeños." in llm.calls[1][1]


async def test_needs_no_model_without_passages(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    response = await suggested(client)

    assert response.json() == {"questions": []}
    assert llm.calls == []
    assert await stored_sets(db_engine) == []


@pytest.mark.usefixtures("terraza")
async def test_a_reply_that_isnt_the_expected_json_is_tried_once_more(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = ["Claro, aquí van algunas preguntas.", reply(SUNDAYS)]

    body = (await suggested(client)).json()

    assert body == {"questions": ["¿Abren los domingos?"]}
    [stored] = await stored_sets(db_engine)
    # Both calls are paid for.
    assert (stored["llm_calls"], stored["input_tokens"]) == (2, 2000)


@pytest.mark.usefixtures("terraza")
async def test_two_invalid_replies_leave_none_until_the_passages_change(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.with_documents_replies = ["", "{}"]

    first = (await suggested(client)).json()
    again = (await suggested(client)).json()

    assert first == again == {"questions": []}
    # The same passages would get the same reply: not asked again.
    assert len(llm.calls) == 2
    [stored] = await stored_sets(db_engine)
    assert stored["questions"] == []


@pytest.mark.usefixtures("terraza")
async def test_keeps_only_questions_answered_by_a_passage_it_was_given(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [reply((9, "Is there parking?", "¿Hay parqueadero?"), SUNDAYS)]

    body = (await suggested(client)).json()

    assert body == {"questions": ["¿Abren los domingos?"]}


@pytest.mark.usefixtures("terraza")
async def test_when_the_model_cant_be_reached_the_next_call_tries_again(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    llm.error = LlmError("status 503")

    failed = (await suggested(client)).json()

    assert failed == {"questions": []}
    assert await stored_sets(db_engine) == []

    llm.error = None
    llm.with_documents_replies = [reply(SUNDAYS)]

    assert (await suggested(client)).json() == {"questions": ["¿Abren los domingos?"]}


async def test_never_shows_another_business_suggestions(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine, terraza: UUID
) -> None:
    """Even a set of another business written for the very same passages."""
    fingerprint = await current_fingerprint(db_engine, terraza)
    async with db_engine.begin() as connection:
        other = await seed_business(connection, "user_owner_b")
        await seed_suggestions(connection, other, fingerprint=fingerprint, questions=[PARKING])
    llm.with_documents_replies = [reply(SUNDAYS)]

    body = (await suggested(client)).json()

    assert body == {"questions": ["¿Abren los domingos?"]}
    assert len(llm.calls) == 1


async def test_going_back_to_earlier_passages_needs_no_new_call(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine, terraza: UUID
) -> None:
    """A document added and then deleted: the questions from before come back."""
    llm.with_documents_replies = [reply(SUNDAYS), reply(DOGS)]
    before = (await suggested(client)).json()
    async with db_engine.begin() as connection:
        added = await seed_document(connection, terraza, "reglas.md", ["Se permiten perros."])
    await suggested(client)
    async with db_engine.begin() as connection:
        await connection.execute(text("DELETE FROM documents WHERE id = :id"), {"id": added})

    after = (await suggested(client)).json()

    assert after == before == {"questions": ["¿Abren los domingos?"]}
    assert len(llm.calls) == 2


async def test_a_new_prompt_writes_them_again(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine, terraza: UUID
) -> None:
    fingerprint = await current_fingerprint(db_engine, terraza)
    async with db_engine.begin() as connection:
        await seed_suggestions(
            connection,
            terraza,
            fingerprint=fingerprint,
            prompt_version="suggested_questions.v0",
            questions=[PARKING],
        )
    llm.with_documents_replies = [reply(SUNDAYS)]

    body = (await suggested(client)).json()

    assert body == {"questions": ["¿Abren los domingos?"]}
    assert len(llm.calls) == 1


async def test_needs_a_session(client: AsyncClient) -> None:
    response = await client.get("/suggested-questions", params={"locale": "es"})

    assert response.status_code == 401


@pytest.mark.usefixtures("db_engine")
async def test_rejects_a_language_it_doesnt_speak(client: AsyncClient) -> None:
    response = await client.get("/suggested-questions", params={"locale": "fr"}, headers=bearer())

    assert response.status_code == 422
    assert response.json()["error"] == {
        "code": "VALIDATION_ERROR",
        "params": {"fields": ["locale"]},
    }


# The owner's own questions (8.1c), saved in the Assistant.
KIDS: dict[str, str | None] = {"en": "Do you have a kids' menu?", "es": "¿Tienen menú infantil?"}
MUSIC: dict[str, str | None] = {"en": None, "es": "¿Hay música en vivo?"}


async def save_owner_questions(
    client: AsyncClient, questions: list[dict[str, str | None]] | None, owner: str = "user_owner_a"
) -> None:
    body = {"name": None, "greeting_en": None, "greeting_es": None, "contact": None}
    response = await client.put(
        "/assistant", json=body | {"suggested_questions": questions}, headers=bearer(owner)
    )
    assert response.status_code == 200


@pytest.mark.usefixtures("terraza")
async def test_the_owner_questions_replace_askits_with_no_model_call(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine
) -> None:
    await save_owner_questions(client, [KIDS, MUSIC])

    spanish = (await suggested(client, "es")).json()
    english = (await suggested(client, "en")).json()

    assert spanish == {"questions": ["¿Tienen menú infantil?", "¿Hay música en vivo?"]}
    # Without an English version, the Spanish one shows.
    assert english == {"questions": ["Do you have a kids' menu?", "¿Hay música en vivo?"]}
    assert llm.calls == []
    assert await stored_sets(db_engine) == []


async def test_the_owner_questions_stay_when_the_documents_change(
    client: AsyncClient, llm: FakeLlm, db_engine: AsyncEngine, terraza: UUID
) -> None:
    await save_owner_questions(client, [KIDS])
    async with db_engine.begin() as connection:
        await seed_document(connection, terraza, "reglas.md", ["Se permiten perros pequeños."])

    body = (await suggested(client)).json()

    assert body == {"questions": ["¿Tienen menú infantil?"]}
    assert llm.calls == []


@pytest.mark.usefixtures("terraza")
async def test_an_empty_list_shows_none_and_null_brings_askits_back(
    client: AsyncClient, llm: FakeLlm
) -> None:
    llm.with_documents_replies = [reply(SUNDAYS)]
    await save_owner_questions(client, [])
    none = (await suggested(client)).json()
    await save_owner_questions(client, None)

    askits = (await suggested(client)).json()

    assert none == {"questions": []}
    assert askits == {"questions": ["¿Abren los domingos?"]}
    assert len(llm.calls) == 1


@pytest.mark.usefixtures("terraza")
async def test_generated_gives_askits_in_both_languages_even_with_the_owner_questions(
    client: AsyncClient, llm: FakeLlm
) -> None:
    await save_owner_questions(client, [KIDS])
    llm.with_documents_replies = [reply(SUNDAYS)]

    first = await client.get("/suggested-questions/generated", headers=bearer())
    second = await client.get("/suggested-questions/generated", headers=bearer())

    assert first.status_code == 200
    assert first.json() == second.json()
    assert first.json() == {
        "questions": [{"en": "Do you open on Sundays?", "es": "¿Abren los domingos?"}]
    }
    assert len(llm.calls) == 1


@pytest.mark.usefixtures("terraza")
async def test_never_shows_another_business_owner_questions(
    client: AsyncClient, llm: FakeLlm
) -> None:
    await save_owner_questions(client, [KIDS], owner="user_owner_b")
    llm.with_documents_replies = [reply(SUNDAYS)]

    body = (await suggested(client)).json()

    assert body == {"questions": ["¿Abren los domingos?"]}
    assert len(llm.calls) == 1
