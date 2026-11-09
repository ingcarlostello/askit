"""The queries as the owner role, which Row-Level Security doesn't apply to:
only their own business filter keeps businesses apart here (rules, 16)."""

from uuid import UUID

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.core.db import create_session_factory
from askit_api.suggestions import repository
from askit_api.suggestions.constants import SUGGESTIONS_PROMPT
from askit_api.suggestions.helpers import SamplePassage
from tests.suggestions.seed import seed_business, seed_document, seed_suggestions

pytestmark = pytest.mark.db

PASSAGES_A = "a" * 32
PASSAGES_B = "b" * 32


async def fingerprint(db_engine: AsyncEngine, business_id: UUID) -> str | None:
    async with create_session_factory(db_engine)() as session:
        return await repository.passages_fingerprint(session, business_id)


async def sample(db_engine: AsyncEngine, business_id: UUID, limit: int = 10) -> list[str]:
    async with create_session_factory(db_engine)() as session:
        passages = await repository.sample_passages(session, business_id, limit=limit)
    return [passage.content for passage in passages]


async def found_id(
    db_engine: AsyncEngine,
    business_id: UUID,
    fingerprint: str = PASSAGES_A,
    prompt_version: str = SUGGESTIONS_PROMPT,
) -> UUID | None:
    async with create_session_factory(db_engine)() as session:
        found = await repository.find_suggestions(
            session, business_id, fingerprint=fingerprint, prompt_version=prompt_version
        )
    return found.id if found is not None else None


async def new_business(db_engine: AsyncEngine, owner_user_id: str) -> UUID:
    async with db_engine.begin() as connection:
        return await seed_business(connection, owner_user_id)


async def add_document(
    db_engine: AsyncEngine, business_id: UUID, file_name: str, passages: list[str]
) -> UUID:
    # One transaction each, so each document's passages have their own time.
    async with db_engine.begin() as connection:
        return await seed_document(connection, business_id, file_name, passages)


async def test_no_fingerprint_without_passages(db_engine: AsyncEngine) -> None:
    business_id = await new_business(db_engine, "user_owner_a")

    assert await fingerprint(db_engine, business_id) is None


async def test_the_fingerprint_changes_only_when_the_passages_do(db_engine: AsyncEngine) -> None:
    business_id = await new_business(db_engine, "user_owner_a")
    menu = await add_document(db_engine, business_id, "carta.md", ["Risotto"])
    first = await fingerprint(db_engine, business_id)

    assert first is not None
    assert await fingerprint(db_engine, business_id) == first

    await add_document(db_engine, business_id, "horario.md", ["Abrimos a las 12"])
    added = await fingerprint(db_engine, business_id)
    async with db_engine.begin() as connection:
        await connection.execute(text("DELETE FROM documents WHERE id = :id"), {"id": menu})
    deleted = await fingerprint(db_engine, business_id)

    assert len({first, added, deleted}) == 3


async def test_the_sample_takes_each_document_in_turn_newest_first(db_engine: AsyncEngine) -> None:
    business_id = await new_business(db_engine, "user_owner_a")
    await add_document(db_engine, business_id, "carta.md", ["Risotto", "Lasaña", "Postres"])
    await add_document(db_engine, business_id, "horario.md", ["Abrimos a las 12", "Lunes cerrado"])

    assert await sample(db_engine, business_id, limit=4) == [
        "Abrimos a las 12",
        "Risotto",
        "Lunes cerrado",
        "Lasaña",
    ]


async def test_the_sample_keeps_each_passage_source(db_engine: AsyncEngine) -> None:
    business_id = await new_business(db_engine, "user_owner_a")
    await add_document(db_engine, business_id, "carta.md", ["Risotto"])

    async with create_session_factory(db_engine)() as session:
        passages = await repository.sample_passages(session, business_id, limit=1)

    assert passages == [SamplePassage(source_name="carta.md", content="Risotto")]


async def test_finds_the_newest_set_for_these_passages_and_prompt(db_engine: AsyncEngine) -> None:
    business_id = await new_business(db_engine, "user_owner_a")
    async with db_engine.begin() as connection:
        await seed_suggestions(connection, business_id, fingerprint=PASSAGES_A)
    async with db_engine.begin() as connection:
        newest = await seed_suggestions(connection, business_id, fingerprint=PASSAGES_A)
    async with db_engine.begin() as connection:
        await seed_suggestions(connection, business_id, fingerprint=PASSAGES_B)
        await seed_suggestions(
            connection, business_id, fingerprint=PASSAGES_A, prompt_version="suggested_questions.v0"
        )

    assert await found_id(db_engine, business_id) == newest


async def test_finds_none_for_other_passages_or_another_prompt(db_engine: AsyncEngine) -> None:
    business_id = await new_business(db_engine, "user_owner_a")
    async with db_engine.begin() as connection:
        await seed_suggestions(
            connection, business_id, fingerprint=PASSAGES_A, prompt_version="suggested_questions.v0"
        )

    assert await found_id(db_engine, business_id, fingerprint=PASSAGES_B) is None
    assert await found_id(db_engine, business_id, fingerprint=PASSAGES_A) is None


async def test_the_query_filter_alone_keeps_other_businesses_out(db_engine: AsyncEngine) -> None:
    business_a = await new_business(db_engine, "user_owner_a")
    business_b = await new_business(db_engine, "user_owner_b")
    await add_document(db_engine, business_a, "carta.md", ["Risotto"])
    before = await fingerprint(db_engine, business_a)
    await add_document(db_engine, business_b, "parqueadero.md", ["Parqueadero gratis"])
    async with db_engine.begin() as connection:
        await seed_suggestions(connection, business_b, fingerprint=PASSAGES_A)

    assert await fingerprint(db_engine, business_a) == before
    assert await sample(db_engine, business_a) == ["Risotto"]
    assert await found_id(db_engine, business_a, fingerprint=PASSAGES_A) is None
    assert await found_id(db_engine, business_b, fingerprint=PASSAGES_A) is not None
