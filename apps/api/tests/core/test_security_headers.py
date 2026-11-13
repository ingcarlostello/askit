import pytest
from httpx import AsyncClient


@pytest.mark.parametrize(
    "path",
    [
        pytest.param("/health", id="ok"),
        pytest.param("/businesses/me", id="unauthorized"),
        pytest.param("/no-such-path", id="not-found"),
    ],
)
async def test_every_response_carries_the_security_headers(client: AsyncClient, path: str) -> None:
    response = await client.get(path)

    assert response.headers["strict-transport-security"] == "max-age=63072000"
    assert response.headers["x-content-type-options"] == "nosniff"
