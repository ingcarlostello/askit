from starlette.datastructures import Headers
from starlette.types import ASGIApp, Receive, Scope, Send

from askit_api.core.errors import error_response


class RequestSizeLimitMiddleware:
    """Rejects a request bigger than any valid upload before its body is read,
    so nobody can make the API buffer a huge file. Uploads already can't exceed
    the storage limit; this guards the transport."""

    def __init__(self, app: ASGIApp, max_bytes: int) -> None:
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http":
            headers = Headers(scope=scope)
            length = headers.get("content-length")
            if length is not None and (not length.isdigit() or int(length) > self.max_bytes):
                await error_response("REQUEST_TOO_LARGE", 413)(scope, receive, send)
                return
            # A body sent without its length (chunked) can't be checked up front.
            if length is None and "chunked" in headers.get("transfer-encoding", "").lower():
                await error_response("LENGTH_REQUIRED", 411)(scope, receive, send)
                return
        await self.app(scope, receive, send)
