import pytest
from sqlalchemy.ext.asyncio import AsyncEngine

from tests.retrieval.seed import QUESTION, Catalog, Passage, seed_passages, vector


@pytest.fixture
async def catalog(db_engine: AsyncEngine) -> Catalog:
    """Business A, La Terraza, with passages at known distances from QUESTION.
    Business B has one passage, the question itself: a search that crossed
    businesses would return it first."""
    async with db_engine.begin() as connection:
        a = await seed_passages(
            connection,
            "user_owner_a",
            [
                Passage("Risotto de hongos", vector(1.0)),
                Passage("Lasaña de berenjena", vector(0.0, 1.0)),
                Passage("Horario de cocina", vector(0.0, 0.0, 1.0)),
                # The question's own direction, from another model: not comparable.
                Passage("Carta antigua", QUESTION, model="voyage-3"),
            ],
        )
        b = await seed_passages(connection, "user_owner_b", [Passage("Parqueadero", QUESTION)])
    return Catalog(a=a, b=b)
