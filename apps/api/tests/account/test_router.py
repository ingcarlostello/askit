"""GET /account and PUT /account/preferences (plan, 8.7a): Account's settings,
for any account that has or had the dashboard, a limited one included. Any
other account, a deleted one first of all, gets no Account and no row."""

from datetime import UTC, datetime, timedelta

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.billing.service import BillingRules, BillingService
from askit_api.core.db import create_session_factory
from askit_api.limits.dependencies import get_now
from tests.billing.seed import seed_checkout, seed_subscription, seed_tombstone
from tests.conftest import bearer, issue_token, make_settings

URL = "/account"
PREFERENCES_URL = "/account/preferences"
NOW = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)
COMP = "user_owner_a"
BUYER = "user_buyer"
PREFERENCES = {
    "locale": "en",
    "time_zone": "America/Bogota",
    "theme": "dark",
    "card_shadow": "optimized",
}
DEFAULTS = {"locale": None, "time_zone": None, "theme": "light", "card_shadow": "none"}


@pytest.fixture(autouse=True)
def clock(app: FastAPI) -> None:
    app.dependency_overrides[get_now] = lambda: NOW


async def account_rows(db_engine: AsyncEngine) -> list[tuple[object, ...]]:
    async with db_engine.connect() as connection:
        rows = await connection.execute(
            text("SELECT user_id, email, locale, time_zone, theme, card_shadow FROM accounts")
        )
        return [tuple(row) for row in rows]


async def test_needs_a_session(client: AsyncClient) -> None:
    assert (await client.get(URL)).status_code == 401
    assert (await client.put(PREFERENCES_URL, json=PREFERENCES)).status_code == 401


@pytest.mark.db
async def test_an_account_that_saved_nothing_reads_the_defaults_and_writes_nothing(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    response = await client.get(URL, headers=bearer(COMP))

    assert response.status_code == 200
    assert response.json() == DEFAULTS
    assert await account_rows(db_engine) == []


@pytest.mark.db
async def test_saves_the_settings_and_keeps_the_rest_of_the_account(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        await connection.execute(
            text("INSERT INTO accounts (user_id, email, locale) VALUES (:id, :email, 'es')"),
            {"id": COMP, "email": "ana@example.com"},
        )

    saved = await client.put(PREFERENCES_URL, json=PREFERENCES, headers=bearer(COMP))
    read = await client.get(URL, headers=bearer(COMP))

    assert saved.status_code == 200
    assert saved.json() == read.json() == PREFERENCES
    assert await account_rows(db_engine) == [
        (COMP, "ana@example.com", "en", "America/Bogota", "dark", "optimized")
    ]


@pytest.mark.db
async def test_an_account_without_a_row_gets_one_and_automatic_is_no_zone(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    body = {**PREFERENCES, "time_zone": None}

    response = await client.put(PREFERENCES_URL, json=body, headers=bearer(COMP))

    assert response.status_code == 200
    assert response.json() == body
    assert await account_rows(db_engine) == [(COMP, None, "en", None, "dark", "optimized")]


@pytest.mark.db
async def test_the_language_picked_in_account_is_the_one_its_emails_use(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    session = {"Authorization": f"Bearer {issue_token(COMP, claims={'email': 'ana@x.co'})}"}
    # The first visit keeps the page's language; Account changes it; a later
    # visit in the other language doesn't take it back.
    await client.get("/billing/status", params={"locale": "es"}, headers=session)
    await client.put(PREFERENCES_URL, json=PREFERENCES, headers=session)
    await client.get("/billing/status", params={"locale": "es"}, headers=session)

    async with create_session_factory(db_engine)() as db_session:
        billing = BillingService(db_session, BillingRules.from_settings(make_settings()))
        contact = await billing.contact(COMP)

    assert contact is not None
    assert contact.locale == "en"


@pytest.mark.db
@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"time_zone": "Mars/Olympus_Mons"}, "time_zone"),
        ({"time_zone": "America/" + "x" * 60}, "time_zone"),
        ({"theme": "sepia"}, "theme"),
        ({"card_shadow": "huge"}, "card_shadow"),
        ({"locale": "fr"}, "locale"),
        ({"locale": None}, "locale"),
        ({"font": "serif"}, "font"),
    ],
)
async def test_refuses_a_setting_out_of_its_list_naming_only_the_field(
    client: AsyncClient, db_engine: AsyncEngine, change: dict[str, object], field: str
) -> None:
    response = await client.put(
        PREFERENCES_URL, json={**PREFERENCES, **change}, headers=bearer(COMP)
    )

    assert response.status_code == 422
    assert response.json() == {"error": {"code": "VALIDATION_ERROR", "params": {"fields": [field]}}}
    assert await account_rows(db_engine) == []


@pytest.mark.db
async def test_a_limited_account_still_has_account(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    # Its plan ended two days ago: its data is kept, so it may still export or delete.
    async with db_engine.begin() as connection:
        await seed_subscription(
            connection, BUYER, status="canceled", ended_at=NOW - timedelta(days=2)
        )

    read = await client.get(URL, headers=bearer(BUYER))
    saved = await client.put(PREFERENCES_URL, json=PREFERENCES, headers=bearer(BUYER))

    assert (read.status_code, saved.status_code) == (200, 200)


@pytest.mark.db
@pytest.mark.parametrize(
    ("case", "code", "rows"),
    [
        # The demo only: never paid.
        ("nothing", "DASHBOARD_NOT_AVAILABLE", []),
        # Its plan ended over 30 days ago: its data is gone.
        ("data_gone", "DASHBOARD_NOT_AVAILABLE", []),
        # A payment on its way: its checkout's consent is its only row.
        ("checkout", "SUBSCRIPTION_PENDING", [(BUYER, None, None, None, "light", "none")]),
    ],
)
async def test_an_account_without_a_dashboard_gets_no_account_and_no_settings(
    client: AsyncClient,
    db_engine: AsyncEngine,
    case: str,
    code: str,
    rows: list[tuple[object, ...]],
) -> None:
    async with db_engine.begin() as connection:
        if case == "data_gone":
            await seed_subscription(
                connection, BUYER, status="canceled", ended_at=NOW - timedelta(days=31)
            )
        if case == "checkout":
            await seed_checkout(connection, BUYER, NOW - timedelta(minutes=10))

    read = await client.get(URL, headers=bearer(BUYER))
    saved = await client.put(PREFERENCES_URL, json=PREFERENCES, headers=bearer(BUYER))

    for response in (read, saved):
        assert response.status_code == 403
        assert response.json()["error"]["code"] == code
    assert await account_rows(db_engine) == rows


@pytest.mark.db
async def test_a_deleted_account_is_refused_before_anything_is_written(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    # Comp, so it would have access: its session outlived its deletion.
    async with db_engine.begin() as connection:
        await seed_tombstone(connection, COMP)

    read = await client.get(URL, headers=bearer(COMP))
    saved = await client.put(PREFERENCES_URL, json=PREFERENCES, headers=bearer(COMP))

    for response in (read, saved):
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "ACCOUNT_DELETED"
    assert await account_rows(db_engine) == []
