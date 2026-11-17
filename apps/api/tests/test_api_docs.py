"""/docs and /redoc exist only in development (plan, 8.2c): production never
sets API_DOCS_ENABLED. /openapi.json stays, for the web's types."""

import pytest
from httpx import ASGITransport, AsyncClient

from askit_api.main import create_app
from tests.conftest import make_settings


async def statuses(*, api_docs_enabled: bool) -> list[int]:
    settings = make_settings().model_copy(update={"api_docs_enabled": api_docs_enabled})
    transport = ASGITransport(app=create_app(settings))
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        return [
            (await client.get(path)).status_code for path in ("/docs", "/redoc", "/openapi.json")
        ]


@pytest.mark.parametrize(
    ("api_docs_enabled", "expected"), [(False, [404, 404, 200]), (True, [200, 200, 200])]
)
async def test_the_docs_exist_only_when_enabled(
    api_docs_enabled: bool, expected: list[int]
) -> None:
    assert await statuses(api_docs_enabled=api_docs_enabled) == expected
