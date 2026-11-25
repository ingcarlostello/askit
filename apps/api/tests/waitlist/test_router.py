from typing import Any

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.core.legal import DATA_POLICY_VERSION
from askit_api.waitlist.constants import SIGNUPS_PER_IP
from tests.conftest import INTERNAL_SECRET

HEADERS = {"X-Internal-Secret": INTERNAL_SECRET, "X-Client-IP": "203.0.113.7"}


def sign_up(**overrides: Any) -> dict[str, Any]:
    return {
        "name": "Ana Gómez",
        "email": "Ana@Example.com",
        "business_type": "restaurant",
        "locale": "es",
        "consent": True,
        **overrides,
    }


async def test_rejects_a_call_without_the_internal_secret(client: AsyncClient) -> None:
    response = await client.post("/waitlist", json=sign_up())

    assert response.status_code == 401
    assert response.json() == {"error": {"code": "UNAUTHORIZED", "params": {}}}


async def test_rejects_a_call_with_a_wrong_internal_secret(client: AsyncClient) -> None:
    response = await client.post(
        "/waitlist", json=sign_up(), headers={"X-Internal-Secret": "wrong"}
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    ("overrides", "field"),
    [
        ({"consent": False}, "consent"),
        ({"email": "not-an-email"}, "email"),
        ({"name": "   "}, "name"),
        ({"name": "x" * 81}, "name"),
        ({"name": "Ana\r\nBcc: x@y.com"}, "name"),
        ({"locale": "fr"}, "locale"),
        ({"business_type": "bank"}, "business_type"),
    ],
)
async def test_rejects_invalid_fields_without_echoing_them(
    client: AsyncClient, overrides: dict[str, Any], field: str
) -> None:
    response = await client.post("/waitlist", json=sign_up(**overrides), headers=HEADERS)

    assert response.status_code == 422
    assert response.json() == {"error": {"code": "VALIDATION_ERROR", "params": {"fields": [field]}}}


@pytest.mark.db
async def test_stores_the_entry_with_a_lowercased_email_and_proof_of_consent(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    response = await client.post("/waitlist", json=sign_up(), headers=HEADERS)

    assert response.status_code == 202
    assert response.content == b""
    async with db_engine.connect() as connection:
        rows = (await connection.execute(text("SELECT * FROM waitlist_entries"))).mappings().all()
    assert len(rows) == 1
    assert rows[0]["name"] == "Ana Gómez"
    assert rows[0]["email"] == "ana@example.com"
    assert rows[0]["business_type"] == "restaurant"
    assert rows[0]["locale"] == "es"
    assert rows[0]["policy_version"] == DATA_POLICY_VERSION
    assert rows[0]["consented_at"].tzinfo is not None


@pytest.mark.db
async def test_same_email_twice_gets_the_same_answer_and_keeps_the_first_entry(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    first = await client.post("/waitlist", json=sign_up(), headers=HEADERS)
    second = await client.post(
        "/waitlist",
        json=sign_up(name="Someone Else", email="ANA@example.com", locale="en"),
        headers=HEADERS,
    )

    assert first.status_code == second.status_code == 202
    async with db_engine.connect() as connection:
        rows = (
            (await connection.execute(text("SELECT name, locale FROM waitlist_entries")))
            .mappings()
            .all()
        )
    assert [dict(row) for row in rows] == [{"name": "Ana Gómez", "locale": "es"}]


@pytest.mark.db
async def test_rate_limits_sign_ups_from_the_same_ip(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    for attempt in range(SIGNUPS_PER_IP):
        response = await client.post(
            "/waitlist", json=sign_up(email=f"person{attempt}@example.com"), headers=HEADERS
        )
        assert response.status_code == 202

    blocked = await client.post(
        "/waitlist", json=sign_up(email="one-more@example.com"), headers=HEADERS
    )
    other_ip = await client.post(
        "/waitlist",
        json=sign_up(email="neighbour@example.com"),
        headers={**HEADERS, "X-Client-IP": "198.51.100.20"},
    )

    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "RATE_LIMITED"
    assert int(blocked.headers["Retry-After"]) > 0
    assert other_ip.status_code == 202
    async with db_engine.connect() as connection:
        count = (await connection.execute(text("SELECT count(*) FROM waitlist_entries"))).scalar()
    assert count == SIGNUPS_PER_IP + 1
