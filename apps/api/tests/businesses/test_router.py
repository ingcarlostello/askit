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
    assert set(first.json()) == {"id", "created_at", "name"}
    assert await count_businesses(db_engine) == 1


@pytest.mark.db
@pytest.mark.usefixtures("db_engine")
async def test_the_business_has_the_name_written_in_the_assistant(client: AsyncClient) -> None:
    before = await client.get("/businesses/me", headers=bearer())
    await client.put(
        "/assistant",
        json={"name": "La Terraza", "greeting_en": None, "greeting_es": None, "contact": None},
        headers=bearer(),
    )
    after = await client.get("/businesses/me", headers=bearer())

    assert before.json()["name"] is None
    assert after.json()["name"] == "La Terraza"
    assert after.json()["id"] == before.json()["id"]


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


# Every endpoint of the dashboard, each with a well-formed id where it takes one.
ANY_ID = "0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a"
DASHBOARD_ENDPOINTS = [
    ("GET", "/businesses/me"),
    ("GET", "/assistant"),
    ("PUT", "/assistant"),
    ("GET", "/documents"),
    ("POST", "/documents"),
    ("POST", "/documents/text"),
    ("PUT", f"/documents/{ANY_ID}/file"),
    ("DELETE", f"/documents/{ANY_ID}"),
    ("GET", "/conversations"),
    ("GET", f"/conversations/{ANY_ID}"),
    ("GET", "/suggested-questions"),
    ("GET", "/suggested-questions/generated"),
    ("POST", "/chat/test"),
    ("GET", "/chat/test/quota"),
]


@pytest.mark.db
@pytest.mark.parametrize(("method", "path"), DASHBOARD_ENDPOINTS)
async def test_every_dashboard_endpoint_turns_away_an_account_off_the_owner_list(
    client: AsyncClient, db_engine: AsyncEngine, method: str, path: str
) -> None:
    response = await client.request(method, path, headers=bearer("user_visitor"))

    assert response.status_code == 403
    assert response.json() == {"error": {"code": "DASHBOARD_NOT_AVAILABLE", "params": {}}}
    # Turned away before a business is created for it.
    assert await count_businesses(db_engine) == 0


async def test_still_asks_for_a_session_before_the_owner_list(client: AsyncClient) -> None:
    response = await client.get("/documents")

    assert response.status_code == 401
