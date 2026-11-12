import logging
import traceback
from collections.abc import Mapping
from typing import Any, ClassVar, Final

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from askit_api.core.monitoring import report_unexpected

logger = logging.getLogger(__name__)

type ErrorParam = str | int | list[str]


class ErrorDetail(BaseModel):
    code: str
    params: dict[str, ErrorParam] = Field(default_factory=dict)


class ErrorResponse(BaseModel):
    """Body of every error. The API never translates it: the web maps `code`
    to a message in the person's language (rules, 15)."""

    error: ErrorDetail


# Any: FastAPI's `responses` mapping is untyped. For an operation with a path
# or query parameter but no body: without it, the OpenAPI would show FastAPI's
# own 422 body, which the API never sends.
INVALID_REQUEST: Final[dict[int | str, dict[str, Any]]] = {
    422: {"model": ErrorResponse, "description": "VALIDATION_ERROR"}
}


class AppError(Exception):
    """An expected error that is part of the contract, not a crash."""

    code: ClassVar[str] = "APP_ERROR"
    status_code: ClassVar[int] = 400

    def __init__(self, params: Mapping[str, ErrorParam] | None = None) -> None:
        super().__init__(self.code)
        self.params = dict(params or {})

    def headers(self) -> dict[str, str] | None:
        return None


class UnauthorizedError(AppError):
    code = "UNAUTHORIZED"
    status_code = 401

    def headers(self) -> dict[str, str]:
        # A 401 names how to authenticate (RFC 9110, 15.5.2): the dashboard and
        # the demo take a Clerk session token as a Bearer token.
        return {"WWW-Authenticate": "Bearer"}


class RateLimitedError(AppError):
    code = "RATE_LIMITED"
    status_code = 429

    def __init__(self, retry_after_seconds: int) -> None:
        super().__init__({"retry_after_seconds": retry_after_seconds})
        self.retry_after_seconds = retry_after_seconds

    def headers(self) -> dict[str, str]:
        return {"Retry-After": str(self.retry_after_seconds)}


def error_response(
    code: str,
    status_code: int,
    params: Mapping[str, ErrorParam] | None = None,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    body = ErrorResponse(error=ErrorDetail(code=code, params=dict(params or {})))
    return JSONResponse(body.model_dump(), status_code=status_code, headers=headers)


async def handle_app_error(_request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, AppError):
        raise exc
    return error_response(exc.code, exc.status_code, exc.params, exc.headers())


async def handle_validation_error(_request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, RequestValidationError):
        raise exc
    # Field names only: the rejected values may be personal data.
    fields = sorted({_field_name(error) for error in exc.errors() if error.get("loc")})
    return error_response("VALIDATION_ERROR", 422, {"fields": fields})


# Any: a validation error is a free-form dict.
def _field_name(error: Mapping[str, Any]) -> str:
    # JSON that doesn't parse has no field: its location ends at the position
    # where the text broke.
    if error.get("type") == "json_invalid":
        return "body"
    return str(error["loc"][-1])


async def handle_http_error(_request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, HTTPException):
        raise exc
    code = {404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}.get(exc.status_code, "HTTP_ERROR")
    return error_response(code, exc.status_code, headers=exc.headers)


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, handle_app_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.add_exception_handler(HTTPException, handle_http_error)


class UnexpectedErrorMiddleware:
    """Turns any unhandled exception into a generic 500 without details.

    It logs the exception type and stack frames but never the message: messages
    can carry question text, emails or document content (rules, 15 and 16).
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        response_started = False

        async def send_and_track(message: Message) -> None:
            nonlocal response_started
            if message["type"] == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self.app(scope, receive, send_and_track)
        except Exception as exc:
            logger.error(
                "unexpected_error type=%s path=%s\n%s",
                type(exc).__name__,
                scope.get("path", ""),
                "".join(traceback.format_tb(exc.__traceback__)),
            )
            # Caught here, so nothing above reports it: Sentry gets it from us.
            report_unexpected(exc)
            # Once the response has started, the client only sees a closed connection.
            if not response_started:
                await error_response("INTERNAL_ERROR", 500)(scope, receive, send)
