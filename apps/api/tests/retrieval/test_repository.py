"""The search as the owner role, which Row-Level Security doesn't apply to: only
the query's own business filter keeps businesses apart here (rules, 16)."""

from uuid import UUID

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.core.db import create_session_factory
from askit_api.retrieval import repository
from askit_api.retrieval.repository import RetrievedChunk
from tests.retrieval.seed import MODEL, QUESTION, Catalog

pytestmark = pytest.mark.db

LA_TERRAZA_BY_CLOSENESS = ["Risotto de hongos", "Lasaña de berenjena", "Horario de cocina"]


async def search(
    db_engine: AsyncEngine, business_id: UUID, *, top_k: int = 5
) -> list[RetrievedChunk]:
    async with create_session_factory(db_engine)() as session:
        return await repository.search_chunks(
            session, business_id, QUESTION, embedding_model=MODEL, top_k=top_k
        )


async def test_returns_the_business_passages_closest_first(
    db_engine: AsyncEngine, catalog: Catalog
) -> None:
    found = await search(db_engine, catalog.a.business_id)

    assert [chunk.content for chunk in found] == LA_TERRAZA_BY_CLOSENESS
    assert [chunk.score for chunk in found] == pytest.approx([0.894, 0.447, 0.0], abs=1e-3)


async def test_returns_what_the_citation_needs(db_engine: AsyncEngine, catalog: Catalog) -> None:
    closest = (await search(db_engine, catalog.a.business_id))[0]

    assert closest.id == catalog.a.chunk_ids["Risotto de hongos"]
    assert closest.document_id == catalog.a.document_id
    assert closest.source_name == "carta.md"
    assert closest.format == "md"
    assert closest.location == {"kind": "section", "section": "Risotto de hongos"}


async def test_the_query_filter_alone_keeps_other_businesses_out(
    db_engine: AsyncEngine, catalog: Catalog
) -> None:
    parking = catalog.b.chunk_ids["Parqueadero"]

    found_for_a = await search(db_engine, catalog.a.business_id)
    found_for_b = await search(db_engine, catalog.b.business_id)

    assert parking not in {chunk.id for chunk in found_for_a}
    assert [chunk.id for chunk in found_for_b] == [parking]
    assert found_for_b[0].score == pytest.approx(1.0, abs=1e-6)


async def test_skips_passages_embedded_with_another_model(
    db_engine: AsyncEngine, catalog: Catalog
) -> None:
    found = await search(db_engine, catalog.a.business_id)

    assert "Carta antigua" not in {chunk.content for chunk in found}


async def test_returns_at_most_top_k_passages(db_engine: AsyncEngine, catalog: Catalog) -> None:
    found = await search(db_engine, catalog.a.business_id, top_k=2)

    assert [chunk.content for chunk in found] == LA_TERRAZA_BY_CLOSENESS[:2]
