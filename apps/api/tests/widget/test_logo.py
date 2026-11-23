"""The logo through the API (plan, 8.3c): the owner uploads it in the Widget &
link section, and askit.site's server asks for it by the business's key.
askit_app with Row-Level Security."""

import hashlib
from datetime import timedelta

import pytest
from fastapi import FastAPI
from httpx import AsyncClient, Response
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.widget.constants import LOGO_MAX_BYTES
from askit_api.widget.router import get_logo_rate_limiter
from tests.conftest import INTERNAL_SECRET, bearer
from tests.widget.images import GIF, JPEG_IMAGE, JPEG_WITH_METADATA, PNG, SOI, SVG, WEBP

# db_engine empties the tables before each test.
pytestmark = [pytest.mark.db, pytest.mark.usefixtures("db_engine")]

SERVER = {"X-Internal-Secret": INTERNAL_SECRET, "X-Client-IP": "203.0.113.7"}


async def name_business(client: AsyncClient, user: str = "user_owner_a") -> str:
    """Names the owner's business and returns its key."""
    response = await client.put(
        "/assistant",
        json={"name": "La Terraza", "greeting_en": None, "greeting_es": None, "contact": None},
        headers=bearer(user),
    )
    assert response.status_code == 200
    key: str = (await client.get("/widget", headers=bearer(user))).json()["public_key"]
    return key


async def upload(
    client: AsyncClient, name: str, data: bytes, user: str = "user_owner_a"
) -> Response:
    return await client.put("/widget/logo", files={"file": (name, data)}, headers=bearer(user))


async def served(client: AsyncClient, key: str, version: str | None = None) -> Response:
    params = {} if version is None else {"v": version}
    return await client.get(f"/logos/{key}", params=params, headers=SERVER)


def version_of(image: bytes) -> str:
    return hashlib.sha256(image).hexdigest()


@pytest.mark.parametrize(
    ("name", "data", "content_type"),
    [("logo.png", PNG, "image/png"), ("Logo.WEBP", WEBP, "image/webp")],
)
async def test_a_logo_is_kept_as_uploaded_and_served_for_good_at_its_version(
    client: AsyncClient, name: str, data: bytes, content_type: str
) -> None:
    key = await name_business(client)

    saved = await upload(client, name, data)
    logo = await served(client, key, version_of(data))

    assert saved.status_code == 200
    assert saved.json()["logo_version"] == version_of(data)
    assert (logo.status_code, logo.content, logo.headers["content-type"]) == (
        200,
        data,
        content_type,
    )
    assert logo.headers["cache-control"] == "public, max-age=31536000, immutable"


async def test_a_jpeg_loses_its_metadata(client: AsyncClient) -> None:
    key = await name_business(client)

    saved = await upload(client, "foto.jpg", JPEG_WITH_METADATA)
    logo = await served(client, key, saved.json()["logo_version"])

    assert saved.json()["logo_version"] == version_of(JPEG_IMAGE)
    assert logo.content == JPEG_IMAGE


async def test_a_new_logo_gets_a_new_version_and_old_ones_arent_cached(
    client: AsyncClient,
) -> None:
    key = await name_business(client)
    await upload(client, "logo.png", PNG)

    replaced = await upload(client, "logo.webp", WEBP)
    old = await served(client, key, version_of(PNG))
    unversioned = await served(client, key)

    assert replaced.json()["logo_version"] == version_of(WEBP)
    assert [response.content for response in (old, unversioned)] == [WEBP, WEBP]
    assert {response.headers["cache-control"] for response in (old, unversioned)} == {"no-cache"}


@pytest.mark.parametrize(
    ("name", "data", "code"),
    [
        ("logo.gif", GIF, "UNSUPPORTED_LOGO_FORMAT"),
        ("logo.svg", SVG, "UNSUPPORTED_LOGO_FORMAT"),
        ("logo.png", JPEG_IMAGE, "UNSUPPORTED_LOGO_FORMAT"),
        ("logo", PNG, "UNSUPPORTED_LOGO_FORMAT"),
        ("logo.png", b"", "UNSUPPORTED_LOGO_FORMAT"),
        ("logo.jpg", SOI + b"\xff\xe0\x00\x10JFIF", "LOGO_UNREADABLE"),
    ],
)
async def test_refuses_a_logo_that_isnt_a_png_jpeg_or_webp(
    client: AsyncClient, db_engine: AsyncEngine, name: str, data: bytes, code: str
) -> None:
    await name_business(client)

    response = await upload(client, name, data)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == code
    assert await logos_stored(db_engine) == 0


async def test_refuses_a_logo_over_256_kb(client: AsyncClient) -> None:
    await name_business(client)

    response = await upload(client, "logo.png", PNG + bytes(LOGO_MAX_BYTES))

    assert response.status_code == 422
    assert response.json() == {
        "error": {"code": "LOGO_TOO_LARGE", "params": {"limit_bytes": LOGO_MAX_BYTES}}
    }


async def test_a_business_without_a_name_has_no_logo_yet(client: AsyncClient) -> None:
    response = await upload(client, "logo.png", PNG)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "BUSINESS_NAME_REQUIRED"


async def test_a_demo_business_has_no_logo(client: AsyncClient, db_engine: AsyncEngine) -> None:
    await name_business(client, "user_terraza_admin")
    async with db_engine.begin() as connection:
        await connection.execute(
            text("UPDATE businesses SET demo_slug = 'la-terraza' WHERE owner_user_id = :owner"),
            {"owner": "user_terraza_admin"},
        )

    response = await upload(client, "logo.png", PNG, "user_terraza_admin")

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "DEMO_BUSINESS"


async def test_a_removed_logo_is_gone(client: AsyncClient, db_engine: AsyncEngine) -> None:
    key = await name_business(client)
    await upload(client, "logo.png", PNG)

    removed = await client.delete("/widget/logo", headers=bearer())
    again = await client.delete("/widget/logo", headers=bearer())
    logo = await served(client, key, version_of(PNG))

    assert [removed.status_code, again.status_code] == [200, 200]
    assert removed.json()["logo_version"] is None
    assert logo.status_code == 404
    assert logo.json()["error"]["code"] == "LOGO_NOT_FOUND"
    assert await logos_stored(db_engine) == 0


async def test_each_key_serves_only_its_own_business_logo(client: AsyncClient) -> None:
    terraza = await name_business(client)
    fogon = await name_business(client, "user_owner_b")
    await upload(client, "logo.png", PNG)

    responses = [await served(client, key) for key in (terraza, fogon, "pk_00000000000000000000")]

    assert [response.status_code for response in responses] == [200, 404, 404]


async def test_a_malformed_key_is_refused(client: AsyncClient) -> None:
    response = await served(client, "pk_LaTerraza")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


async def test_only_askits_server_can_ask_for_a_logo(client: AsyncClient) -> None:
    key = await name_business(client)
    await upload(client, "logo.png", PNG)

    response = await client.get(f"/logos/{key}")

    assert response.status_code == 401


async def test_one_ip_asking_too_often_waits(client: AsyncClient, app: FastAPI) -> None:
    key = await name_business(client)
    await upload(client, "logo.png", PNG)
    limiter = SlidingWindowRateLimiter(2, timedelta(minutes=1))
    app.dependency_overrides[get_logo_rate_limiter] = lambda: limiter

    responses = [await served(client, key) for _ in range(3)]
    other_ip = await client.get(f"/logos/{key}", headers=SERVER | {"X-Client-IP": "198.51.100.4"})

    assert [response.status_code for response in responses] == [200, 200, 429]
    assert responses[-1].json()["error"]["code"] == "RATE_LIMITED"
    assert "retry-after" in responses[-1].headers
    assert other_ip.status_code == 200


async def logos_stored(db_engine: AsyncEngine) -> int:
    async with db_engine.connect() as connection:
        count = await connection.scalar(text("SELECT count(*) FROM widget_logos"))
    return int(count or 0)
