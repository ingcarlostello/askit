"""Resend over its HTTP API, the only module that talks to Resend (rules, 8).
Askit calls it with httpx, without an SDK, as it does Voyage and DeepSeek."""

import asyncio
import logging
import time
from collections.abc import Sequence
from typing import Final

import httpx
from pydantic import BaseModel, ValidationError

from askit_api.email.base import EmailError, EmailMessage

logger = logging.getLogger(__name__)

EMAILS_URL: Final = "https://api.resend.com/emails"
# Nobody waits for these emails: longer pauses than the chat's before retrying
# a rate limit, a server error or a network failure.
RETRY_DELAYS: Final = (2.0, 10.0, 30.0)
RETRYABLE_STATUSES: Final = frozenset({429, 500, 502, 503, 504})
TIMEOUT: Final = httpx.Timeout(30.0, connect=5.0)
# Resend's default rate limit is 2 requests a second: one email at a time,
# with at least this many seconds between their starts, stays under it.
MIN_INTERVAL_SECONDS: Final = 0.6


class _SentEmail(BaseModel):
    """The part of Resend's answer that Askit uses, validated (rules, 7)."""

    id: str


class ResendEmailSender:
    def __init__(
        self,
        client: httpx.AsyncClient,
        *,
        api_key: str,
        sender: str,
        retry_delays: Sequence[float] = RETRY_DELAYS,
        min_interval_seconds: float = MIN_INTERVAL_SECONDS,
    ) -> None:
        self._client = client
        self._headers = {"Authorization": f"Bearer {api_key}"}
        self._sender = sender
        self._retry_delays = retry_delays
        self._min_interval_seconds = min_interval_seconds
        self._last_started: float | None = None
        # Background tasks send at the same time (plan, 8.6b): one at a time
        # through the pause, so two never wait for the same one.
        self._pace = asyncio.Lock()

    async def send(self, message: EmailMessage) -> None:
        response = await self._post(
            {
                "from": self._sender,
                "to": [message.to],
                "subject": message.subject,
                "text": message.text,
                "html": message.html,
            },
            idempotency_key=message.idempotency_key,
        )
        try:
            sent = _SentEmail.model_validate_json(response.content)
        except ValidationError as error:
            raise EmailError("invalid response") from error
        # Resend's id finds the email in its logs; it says nothing about the person.
        logger.info("resend_email_sent email_id=%s", sent.id)

    async def _post(self, payload: dict[str, object], *, idempotency_key: str) -> httpx.Response:
        """Retries rate limits, server errors and network failures after each
        pause; any other rejection (a bad key, an unverified sender, an
        invalid address) fails at once."""
        headers = {**self._headers, "Idempotency-Key": idempotency_key}
        pauses = list(self._retry_delays)
        while True:
            await self._keep_rate()
            try:
                response = await self._client.post(
                    EMAILS_URL, json=payload, headers=headers, timeout=TIMEOUT
                )
            except httpx.TransportError as error:
                reason = type(error).__name__
            else:
                if response.is_success:
                    return response
                reason = f"status {response.status_code}"
                if response.status_code not in RETRYABLE_STATUSES:
                    raise EmailError(reason)
            if not pauses:
                raise EmailError(reason)
            pause = pauses.pop(0)
            logger.warning("resend_retry reason=%s pause_seconds=%s", reason, pause)
            await asyncio.sleep(pause)

    async def _keep_rate(self) -> None:
        async with self._pace:
            now = time.monotonic()
            if self._last_started is not None:
                wait = self._last_started + self._min_interval_seconds - now
                if wait > 0:
                    await asyncio.sleep(wait)
            self._last_started = time.monotonic()
