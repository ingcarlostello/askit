"""The business_id filter of the nearest-group search, tested on its own: this
session connects as the owner role, which Row-Level Security doesn't apply to,
so only the WHERE clause keeps the businesses apart (rules, 16)."""

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.core.db import create_session_factory
from askit_api.uncovered import repository
from tests.retrieval.seed import vector
from tests.uncovered.seed import seed_refusals

pytestmark = pytest.mark.db


async def test_the_nearest_group_is_searched_inside_the_business_without_row_level_security(
    db_engine: AsyncEngine,
) -> None:
    async with db_engine.begin() as connection:
        business_a = await seed_refusals(connection, "user_owner_a", 1)
        business_b = await seed_refusals(connection, "user_owner_b", 1)
    question = vector(1.0)

    async with create_session_factory(db_engine)() as session:
        # Business B's group points exactly at the question; A's doesn't.
        await repository.add_group(
            session,
            business_b.business_id,
            embedding=question,
            embedding_model="fake-embeddings",
            kind="not_documented",
        )
        own = await repository.add_group(
            session,
            business_a.business_id,
            embedding=vector(1.0, 1.0),
            embedding_model="fake-embeddings",
            kind="not_documented",
        )
        nearest = await repository.find_nearest_group(
            session, business_a.business_id, question, embedding_model="fake-embeddings"
        )

    assert nearest is not None
    assert nearest.id == own
    assert nearest.similarity == pytest.approx(0.707, abs=0.001)
