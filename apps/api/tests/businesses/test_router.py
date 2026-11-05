import asyncio

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from tests.conftest import bearer


async def count_businesses(db_engine: AsyncEngine) -> int:
    async with db_engine.connect() as connection:
        count = (await connection.execute(text("SELECT count(*) FROM businesses"))).scalar_one()
    return int(count)


async def test_rejects_a_request_without_a_session_token(client: AsyncClient) -> None:
    response = await client.get("/businesses/me")

    assert response.status_code == 401
    assert response.json() == {"error": {"code": "UNAUTHORIZED", "params": {}}}


async def test_rejects_an_invalid_session_token(client: AsyncClient) -> None:
    response = await client.get("/businesses/me", headers={"Authorization": "Bearer not-a-token"})

    assert response.status_code == 401
    assert response.json() == {"error": {"code": "UNAUTHORIZED", "params": {}}}


@pytest.mark.db
async def test_creates_the_business_on_the_first_call_and_returns_it_after(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    first = await client.get("/businesses/me", headers=bearer())
    second = await client.get("/businesses/me", headers=bearer())

    assert first.status_code == second.status_code == 200
    assert first.json() == second.json()
    assert set(first.json()) == {"id", "created_at"}
    assert await count_businesses(db_engine) == 1


@pytest.mark.db
async def test_two_simultaneous_first_calls_create_a_single_business(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    responses = await asyncio.gather(
        *(client.get("/businesses/me", headers=bearer()) for _ in range(2))
    )

    assert [response.status_code for response in responses] == [200, 200]
    assert len({response.json()["id"] for response in responses}) == 1
    assert await count_businesses(db_engine) == 1


@pytest.mark.db
async def test_each_owner_gets_their_own_business(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    owner_a = await client.get("/businesses/me", headers=bearer("user_owner_a"))
    owner_b = await client.get("/businesses/me", headers=bearer("user_owner_b"))

    assert owner_a.json()["id"] != owner_b.json()["id"]
    assert await count_businesses(db_engine) == 2
