from collections.abc import AsyncIterator

from httpx import ASGITransport, AsyncClient
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import PlainTextResponse
from starlette.routing import Route

from askit_api.core.request_limits import RequestSizeLimitMiddleware


async def echo_size(request: Request) -> PlainTextResponse:
    return PlainTextResponse(str(len(await request.body())))


def client_with_limit(max_bytes: int) -> AsyncClient:
    app = Starlette(routes=[Route("/", echo_size, methods=["POST"])])
    limited = RequestSizeLimitMiddleware(app, max_bytes=max_bytes)
    return AsyncClient(transport=ASGITransport(app=limited), base_url="http://test")


async def test_lets_a_body_within_the_limit_through() -> None:
    async with client_with_limit(10) as client:
        response = await client.post("/", content=b"x" * 10)

    assert response.text == "10"


async def test_rejects_a_body_over_the_limit_before_reading_it() -> None:
    async with client_with_limit(10) as client:
        response = await client.post("/", content=b"x" * 11)

    assert response.status_code == 413
    assert response.json() == {"error": {"code": "REQUEST_TOO_LARGE", "params": {}}}


async def test_rejects_a_chunked_body_without_a_length() -> None:
    async def chunks() -> AsyncIterator[bytes]:
        yield b"x"

    async with client_with_limit(10) as client:
        response = await client.post("/", content=chunks())

    assert response.status_code == 411
