"""The Widget & link section through the API (plan, 8.3; design 2f): askit_app
with Row-Level Security."""

import re
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.businesses.constants import PUBLIC_KEY_PATTERN
from askit_api.core.config import get_settings
from tests.conftest import TEST_APP_DATABASE_URL, bearer, make_settings

# db_engine empties the tables before each test.
pytestmark = [pytest.mark.db, pytest.mark.usefixtures("db_engine")]

# Any: a request body is free-form JSON.
WIDGET: dict[str, Any] = {
    "enabled": True,
    "color": "#c7f33c",
    "position": "right",
    "allowed_origins": ["laterraza.co"],
}


async def name_business(client: AsyncClient, user: str = "user_owner_a") -> None:
    response = await client.put(
        "/assistant",
        json={"name": "La Terraza", "greeting_en": None, "greeting_es": None, "contact": None},
        headers=bearer(user),
    )
    assert response.status_code == 200


async def test_starts_without_an_address_and_with_the_widget_on_in_lime_on_the_right(
    client: AsyncClient,
) -> None:
    response = await client.get("/widget", headers=bearer())

    assert response.status_code == 200
    body = response.json()
    assert re.fullmatch(PUBLIC_KEY_PATTERN, body.pop("public_key"))
    assert body == {
        "logo_version": None,
        "has_name": False,
        "is_demo": False,
        "link": {"address": None, "enabled": False},
        "widget": {"enabled": True, "color": "#c7f33c", "position": "right", "allowed_origins": []},
    }


async def test_the_public_key_never_changes(client: AsyncClient) -> None:
    await name_business(client)
    first = await client.get("/widget", headers=bearer())
    await client.put("/widget/settings", json=WIDGET, headers=bearer())
    await client.put("/widget/link", json={"address": "la-terraza"}, headers=bearer())
    last = await client.get("/widget", headers=bearer())

    assert first.json()["public_key"] == last.json()["public_key"]


async def test_saves_the_widget_with_its_sites_as_origins(client: AsyncClient) -> None:
    await name_business(client)
    changes = {
        "enabled": False,
        "color": "#9A3412",
        "position": "left",
        "allowed_origins": ["laterraza.co", "https://www.laterraza.co/carta", "LaTerraza.co"],
    }

    saved = await client.put("/widget/settings", json=changes, headers=bearer())
    read = await client.get("/widget", headers=bearer())

    assert saved.status_code == 200
    assert saved.json() == read.json()
    assert read.json()["has_name"] is True
    assert read.json()["widget"] == {
        "enabled": False,
        "color": "#9a3412",
        "position": "left",
        "allowed_origins": ["https://laterraza.co", "https://www.laterraza.co"],
    }


async def test_refuses_a_site_that_isnt_one_and_says_which(client: AsyncClient) -> None:
    await name_business(client)
    changes = WIDGET | {"allowed_origins": ["laterraza.co", "laterraza"]}

    response = await client.put("/widget/settings", json=changes, headers=bearer())

    assert response.status_code == 422
    assert response.json() == {"error": {"code": "INVALID_ORIGIN", "params": {"index": 1}}}


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        (WIDGET | {"allowed_origins": [f"sitio{n}.co" for n in range(21)]}, "allowed_origins"),
        (WIDGET | {"color": "lime"}, "color"),
        (WIDGET | {"position": "top"}, "position"),
    ],
)
async def test_refuses_settings_out_of_their_shape(
    client: AsyncClient, changes: dict[str, Any], field: str
) -> None:
    await name_business(client)

    response = await client.put("/widget/settings", json=changes, headers=bearer())

    assert response.status_code == 422
    assert response.json() == {"error": {"code": "VALIDATION_ERROR", "params": {"fields": [field]}}}


@pytest.fixture
async def local_client(app: FastAPI, client: AsyncClient) -> AsyncIterator[AsyncClient]:
    """The API with WIDGET_LOCAL_ORIGINS, as in development."""
    settings = make_settings(TEST_APP_DATABASE_URL).model_copy(
        update={"widget_local_origins": True}
    )
    app.dependency_overrides[get_settings] = lambda: settings
    yield client
    app.dependency_overrides.pop(get_settings)


async def test_a_local_site_is_refused_in_production(client: AsyncClient) -> None:
    await name_business(client)
    changes = WIDGET | {"allowed_origins": ["http://127.0.0.1:5500"]}

    response = await client.put("/widget/settings", json=changes, headers=bearer())

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_ORIGIN"


async def test_a_local_site_is_allowed_in_development(local_client: AsyncClient) -> None:
    await name_business(local_client)
    changes = WIDGET | {"allowed_origins": ["http://127.0.0.1:5500"]}

    response = await local_client.put("/widget/settings", json=changes, headers=bearer())

    assert response.status_code == 200
    assert response.json()["widget"]["allowed_origins"] == ["http://127.0.0.1:5500"]


async def test_sets_the_link_address_once_and_turns_it_on_and_off(client: AsyncClient) -> None:
    await name_business(client)
    headers = bearer()

    opened = await client.put(
        "/widget/link", json={"address": "la-terraza", "enabled": True}, headers=headers
    )
    again = await client.put("/widget/link", json={"address": "la-terraza"}, headers=headers)
    other = await client.put("/widget/link", json={"address": "otra-terraza"}, headers=headers)
    closed = await client.put("/widget/link", json={"enabled": False}, headers=headers)

    assert opened.json()["link"] == {"address": "la-terraza", "enabled": True}
    assert again.status_code == 200
    assert other.status_code == 409
    assert other.json()["error"]["code"] == "LINK_ADDRESS_ALREADY_SET"
    assert closed.json()["link"] == {"address": "la-terraza", "enabled": False}


async def test_refuses_an_address_another_business_uses(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    await name_business(client, "user_owner_b")
    await client.put("/widget/link", json={"address": "la-terraza"}, headers=bearer("user_owner_b"))
    await client.get("/widget", headers=bearer("user_owner_fogon"))
    async with db_engine.begin() as connection:
        await connection.execute(
            text("UPDATE businesses SET demo_slug = 'el-fogon' WHERE owner_user_id = :owner"),
            {"owner": "user_owner_fogon"},
        )
    await name_business(client)

    links = [
        await client.put("/widget/link", json={"address": address}, headers=bearer())
        for address in ("la-terraza", "el-fogon")
    ]

    assert [(link.status_code, link.json()["error"]["code"]) for link in links] == [
        (409, "LINK_ADDRESS_TAKEN"),
        (409, "LINK_ADDRESS_TAKEN"),
    ]


@pytest.mark.parametrize(
    ("retired_ago", "status_code"), [(timedelta(days=364), 409), (timedelta(days=366), 200)]
)
async def test_a_deleted_business_address_is_taken_for_twelve_months(
    client: AsyncClient, db_engine: AsyncEngine, retired_ago: timedelta, status_code: int
) -> None:
    async with db_engine.begin() as connection:
        await connection.execute(
            text("INSERT INTO retired_public_slugs (slug, retired_at) VALUES ('la-terraza', :at)"),
            {"at": datetime.now(UTC) - retired_ago},
        )
    await name_business(client)

    response = await client.put("/widget/link", json={"address": "la-terraza"}, headers=bearer())

    assert response.status_code == status_code


@pytest.mark.parametrize(
    ("address", "reason"),
    [("La-Terraza", "format"), ("la terraza", "format"), ("lt", "format"), ("help", "reserved")],
)
async def test_refuses_an_address_out_of_its_rules(
    client: AsyncClient, address: str, reason: str
) -> None:
    await name_business(client)

    response = await client.put("/widget/link", json={"address": address}, headers=bearer())

    assert response.status_code == 422
    assert response.json() == {
        "error": {"code": "INVALID_LINK_ADDRESS", "params": {"reason": reason}}
    }


async def test_turning_the_link_on_needs_an_address(client: AsyncClient) -> None:
    await name_business(client)

    response = await client.put("/widget/link", json={"enabled": True}, headers=bearer())

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "LINK_ADDRESS_REQUIRED"


async def test_a_link_change_says_what_to_change(client: AsyncClient) -> None:
    await name_business(client)

    response = await client.put("/widget/link", json={}, headers=bearer())

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


async def test_a_business_without_a_name_publishes_nothing(client: AsyncClient) -> None:
    widget = await client.put("/widget/settings", json=WIDGET, headers=bearer())
    link = await client.put("/widget/link", json={"address": "la-terraza"}, headers=bearer())

    assert [(widget.status_code, widget.json()["error"]["code"])] == [
        (409, "BUSINESS_NAME_REQUIRED")
    ]
    assert [(link.status_code, link.json()["error"]["code"])] == [(409, "BUSINESS_NAME_REQUIRED")]


async def test_a_demo_business_has_no_link_or_widget(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    await name_business(client, "user_terraza_admin")
    async with db_engine.begin() as connection:
        await connection.execute(
            text("UPDATE businesses SET demo_slug = 'la-terraza' WHERE owner_user_id = :owner"),
            {"owner": "user_terraza_admin"},
        )
    headers = bearer("user_terraza_admin")

    read = await client.get("/widget", headers=headers)
    widget = await client.put("/widget/settings", json=WIDGET, headers=headers)
    link = await client.put("/widget/link", json={"address": "terraza-demo"}, headers=headers)

    assert read.json()["is_demo"] is True
    assert [response.status_code for response in (widget, link)] == [409, 409]
    assert {response.json()["error"]["code"] for response in (widget, link)} == {"DEMO_BUSINESS"}


async def test_the_section_is_only_for_dashboard_owners(client: AsyncClient) -> None:
    response = await client.get("/widget", headers=bearer("user_visitor"))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "DASHBOARD_NOT_AVAILABLE"
