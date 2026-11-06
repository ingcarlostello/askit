"""Row-Level Security on the search, tested on its own: the same similarity
query with its business filter left out on purpose, as askit_app (rules, 16)."""

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from askit_api.core.db import bind_business
from askit_api.documents.models import Chunk
from askit_api.retrieval import repository
from tests.retrieval.seed import MODEL, QUESTION, Catalog

pytestmark = pytest.mark.db

type Sessions = async_sessionmaker[AsyncSession]

UNFILTERED_SEARCH = select(Chunk.id).order_by(Chunk.embedding.cosine_distance(QUESTION)).limit(10)


async def test_row_level_security_alone_keeps_other_businesses_out(
    app_sessions: Sessions, catalog: Catalog
) -> None:
    async with app_sessions() as session:
        await bind_business(session, catalog.a.business_id)
        found = set((await session.scalars(UNFILTERED_SEARCH)).all())

    assert found == set(catalog.a.chunk_ids.values())


async def test_an_unbound_session_finds_no_passage(
    app_sessions: Sessions, catalog: Catalog
) -> None:
    async with app_sessions() as session:
        found = (await session.scalars(UNFILTERED_SEARCH)).all()

    assert found == []


async def test_the_app_role_finds_its_business_passages(
    app_sessions: Sessions, catalog: Catalog
) -> None:
    """How the API searches: bound to the business and filtered by it."""
    async with app_sessions() as session:
        await bind_business(session, catalog.a.business_id)
        found = await repository.search_chunks(
            session, catalog.a.business_id, QUESTION, embedding_model=MODEL, top_k=5
        )

    assert [chunk.content for chunk in found] == [
        "Risotto de hongos",
        "Lasaña de berenjena",
        "Horario de cocina",
    ]
