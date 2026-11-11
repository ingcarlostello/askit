"""The search as a question goes through it in the API: embedded as a query,
then compared with the passages of its business."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from askit_api.core.db import bind_business
from askit_api.retrieval.service import RetrievalService
from tests.conftest import FakeEmbeddings
from tests.retrieval.seed import QUESTION, Catalog

pytestmark = pytest.mark.db


async def test_embeds_the_question_as_a_query_and_searches_its_business(
    app_sessions: async_sessionmaker[AsyncSession],
    catalog: Catalog,
    embeddings: FakeEmbeddings,
) -> None:
    embeddings.query_vector = QUESTION

    async with app_sessions() as session:
        await bind_business(session, catalog.a.business_id)
        found = await RetrievalService(session, embeddings).retrieve(
            catalog.a.business_id, "¿Tienen opciones vegetarianas?"
        )

    assert embeddings.queries == ["¿Tienen opciones vegetarianas?"]
    assert embeddings.calls == []
    assert [chunk.content for chunk in found.passages] == [
        "Risotto de hongos",
        "Lasaña de berenjena",
        "Horario de cocina",
    ]
    assert found.embedding_ms >= 0
    assert found.search_ms >= 0
