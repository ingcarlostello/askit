"""The Resend client against a fake HTTP transport: tests never send real email
(rules, 18)."""

import asyncio
import itertools
import json
import time
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager

import httpx
import pytest

from askit_api.email.base import EmailError, EmailMessage
from askit_api.email.resend import ResendEmailSender

type Reply = Callable[[httpx.Request], httpx.Response]

MESSAGE = EmailMessage(
    to="ana@example.com",
    subject="La demo de Askit ya está abierta",
    text="Hola, Ana:",
    html="<p>Hola, Ana:</p>",
    idempotency_key="launch-email/0b9c8e2e",
)


def accepted(_request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json={"id": "4ef9a417-02e9-4d39-ad75-9611e0fcc33c"})


def status(code: int) -> Reply:
    return lambda _request: httpx.Response(code, json={"name": "synthetic", "message": "synthetic"})


def network_failure(request: httpx.Request) -> httpx.Response:
    raise httpx.ConnectError("synthetic", request=request)


class FakeResend:
    """Answers each request with the next reply (the last one repeats) and
    keeps the requests."""

    def __init__(self, *replies: Reply) -> None:
        self.requests: list[httpx.Request] = []
        self._replies = list(replies)

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        reply = self._replies.pop(0) if len(self._replies) > 1 else self._replies[0]
        return reply(request)


@asynccontextmanager
async def resend_sender(fake: FakeResend) -> AsyncIterator[ResendEmailSender]:
    async with httpx.AsyncClient(transport=httpx.MockTransport(fake)) as http:
        yield ResendEmailSender(
            http,
            api_key="re_test",
            sender="Askit <hola@askit.site>",
            retry_delays=(0.0, 0.0),
            min_interval_seconds=0.0,
        )


async def test_sends_the_email_from_askit_with_its_idempotency_key() -> None:
    fake = FakeResend(accepted)

    async with resend_sender(fake) as sender:
        await sender.send(MESSAGE)

    request = fake.requests[0]
    assert str(request.url) == "https://api.resend.com/emails"
    assert request.headers["Authorization"] == "Bearer re_test"
    assert request.headers["Idempotency-Key"] == "launch-email/0b9c8e2e"
    assert json.loads(request.content) == {
        "from": "Askit <hola@askit.site>",
        "to": ["ana@example.com"],
        "subject": "La demo de Askit ya está abierta",
        "text": "Hola, Ana:",
        "html": "<p>Hola, Ana:</p>",
    }


@pytest.mark.parametrize("failure", [status(429), status(503), network_failure])
async def test_retries_a_rate_limit_a_server_error_or_a_network_failure(failure: Reply) -> None:
    fake = FakeResend(failure, accepted)

    async with resend_sender(fake) as sender:
        await sender.send(MESSAGE)

    assert len(fake.requests) == 2
    # The retry keeps the key, so Resend never sends the email twice.
    assert {request.headers["Idempotency-Key"] for request in fake.requests} == {
        "launch-email/0b9c8e2e"
    }


@pytest.mark.parametrize("code", [401, 403, 409, 422])
async def test_fails_at_once_on_a_rejection_without_naming_the_address(code: int) -> None:
    fake = FakeResend(status(code))

    async with resend_sender(fake) as sender:
        with pytest.raises(EmailError) as raised:
            await sender.send(MESSAGE)

    assert len(fake.requests) == 1
    assert str(raised.value) == f"status {code}"


async def test_gives_up_after_its_retries() -> None:
    fake = FakeResend(status(503))

    async with resend_sender(fake) as sender:
        with pytest.raises(EmailError, match="status 503"):
            await sender.send(MESSAGE)

    assert len(fake.requests) == 3


async def test_emails_sent_at_once_still_start_the_pause_apart() -> None:
    """Background tasks send at the same time (plan, 8.6b): Resend's rate
    limit holds across them. Without the lock, the second and the third
    waited for the same pause and started together."""
    starts: list[float] = []

    def timed(request: httpx.Request) -> httpx.Response:
        starts.append(time.monotonic())
        return accepted(request)

    async with httpx.AsyncClient(transport=httpx.MockTransport(FakeResend(timed))) as http:
        sender = ResendEmailSender(
            http, api_key="re_test", sender="Askit <hola@askit.site>", min_interval_seconds=0.2
        )
        await asyncio.gather(*(sender.send(MESSAGE) for _ in range(3)))

    assert len(starts) == 3
    assert [later - earlier >= 0.19 for earlier, later in itertools.pairwise(starts)] == [
        True,
        True,
    ]


async def test_rejects_an_answer_without_the_emails_id() -> None:
    fake = FakeResend(lambda _request: httpx.Response(200, json={}))

    async with resend_sender(fake) as sender:
        with pytest.raises(EmailError, match="invalid response"):
            await sender.send(MESSAGE)
