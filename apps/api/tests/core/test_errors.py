import logging

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from tests.conftest import WEB_ORIGIN

# Stands for what a crash can carry in its message: a question, an email, a
# passage. Kept out of the `raise` line, which the logged stack frames quote.
PRIVATE_DETAIL = "a question nobody else should read"


def add_failing_route(app: FastAPI) -> None:
    async def fail() -> None:
        raise RuntimeError(PRIVATE_DETAIL)

    app.add_api_route("/test-failure", fail)


async def test_an_unexpected_error_reaches_the_browser_as_a_readable_500(
    app: FastAPI, client: AsyncClient
) -> None:
    add_failing_route(app)

    response = await client.get("/test-failure", headers={"Origin": WEB_ORIGIN})

    assert response.status_code == 500
    assert response.json() == {"error": {"code": "INTERNAL_ERROR", "params": {}}}
    # Without it the browser hides the response, and the web can only tell the
    # owner to check their connection.
    assert response.headers["access-control-allow-origin"] == WEB_ORIGIN


async def test_an_unexpected_error_leaves_its_message_out_of_the_log(
    app: FastAPI,
    client: AsyncClient,
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Migrating the test database runs Alembic's fileConfig in this process,
    # which disables every logger that already exists, this one included.
    monkeypatch.setattr(logging.getLogger("askit_api.core.errors"), "disabled", False)
    add_failing_route(app)

    await client.get("/test-failure")

    assert "unexpected_error type=RuntimeError" in caplog.text
    assert PRIVATE_DETAIL not in caplog.text


async def test_malformed_json_is_reported_on_the_body(client: AsyncClient) -> None:
    response = await client.post(
        "/waitlist", content='{"email": ', headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 422
    # A field name, never the position in the text where the JSON broke.
    assert response.json() == {
        "error": {"code": "VALIDATION_ERROR", "params": {"fields": ["body"]}}
    }


async def test_a_401_tells_the_client_how_to_authenticate(client: AsyncClient) -> None:
    response = await client.get("/businesses/me")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
