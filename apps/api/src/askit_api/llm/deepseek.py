"""DeepSeek over its HTTP API, the only module that talks to DeepSeek (rules, 8).
Its chat API is OpenAI-compatible; Askit calls it with httpx, without an SDK,
as it does Voyage (plan, Phase 5)."""

import asyncio
import logging
import time
from collections.abc import Sequence
from typing import Final

import httpx
from pydantic import BaseModel, ValidationError

from askit_api.llm.base import LlmCompletion, LlmError

logger = logging.getLogger(__name__)

CHAT_COMPLETIONS_URL: Final = "https://api.deepseek.com/chat/completions"
# Answers stick to what the passages say, and repeat from one run to the next,
# which the evaluation needs (Phase 7).
TEMPERATURE: Final = 0.0
# Someone is waiting for the answer: short pauses before retrying a rate
# limit, a server error or a network failure.
RETRY_DELAYS: Final = (1.0, 3.0)
RETRYABLE_STATUSES: Final = frozenset({429, 500, 502, 503, 504})
TIMEOUT: Final = httpx.Timeout(30.0, connect=5.0)


class _Message(BaseModel):
    content: str | None = None


class _Choice(BaseModel):
    message: _Message
    finish_reason: str | None = None


class _Usage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    prompt_cache_hit_tokens: int = 0


class _ChatCompletion(BaseModel):
    """The part of DeepSeek's answer that Askit uses, validated (rules, 7)."""

    model: str
    choices: list[_Choice]
    usage: _Usage


class DeepSeekLlm:
    def __init__(
        self,
        client: httpx.AsyncClient,
        *,
        api_key: str,
        model: str,
        retry_delays: Sequence[float] = RETRY_DELAYS,
    ) -> None:
        self._client = client
        self._headers = {"Authorization": f"Bearer {api_key}"}
        self._model = model
        self._retry_delays = retry_delays

    @property
    def model(self) -> str:
        return self._model

    async def complete_json(self, *, system: str, user: str, max_tokens: int) -> LlmCompletion:
        started = time.perf_counter()
        response = await self._post(
            {
                "model": self._model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "response_format": {"type": "json_object"},
                # Thinking is on by default. Off, the answer comes sooner and
                # its reasoning isn't billed as output.
                "thinking": {"type": "disabled"},
                "max_tokens": max_tokens,
                "temperature": TEMPERATURE,
            }
        )
        latency_ms = round((time.perf_counter() - started) * 1000)
        try:
            body = _ChatCompletion.model_validate_json(response.content)
        except ValidationError as error:
            raise LlmError("invalid response") from error
        if not body.choices:
            raise LlmError("no choices")
        choice = body.choices[0]
        completion = LlmCompletion(
            # JSON mode can answer blank; the caller's validation catches it.
            content=choice.message.content or "",
            model=body.model,
            finish_reason=choice.finish_reason or "unknown",
            input_tokens=body.usage.prompt_tokens,
            cached_input_tokens=body.usage.prompt_cache_hit_tokens,
            output_tokens=body.usage.completion_tokens,
            latency_ms=latency_ms,
        )
        logger.info(
            "deepseek_completion model=%s finish_reason=%s input_tokens=%s"
            " cached_input_tokens=%s output_tokens=%s latency_ms=%s",
            completion.model,
            completion.finish_reason,
            completion.input_tokens,
            completion.cached_input_tokens,
            completion.output_tokens,
            completion.latency_ms,
        )
        return completion

    async def _post(self, payload: dict[str, object]) -> httpx.Response:
        """Retries rate limits, server errors and network failures after each
        pause; any other rejection (a bad key, no balance left, an invalid
        request) fails at once."""
        pauses = list(self._retry_delays)
        while True:
            try:
                response = await self._client.post(
                    CHAT_COMPLETIONS_URL, json=payload, headers=self._headers, timeout=TIMEOUT
                )
            except httpx.TransportError as error:
                reason = type(error).__name__
            else:
                if response.is_success:
                    return response
                reason = f"status {response.status_code}"
                if response.status_code not in RETRYABLE_STATUSES:
                    raise LlmError(reason)
            if not pauses:
                raise LlmError(reason)
            pause = pauses.pop(0)
            logger.warning("deepseek_retry reason=%s pause_seconds=%s", reason, pause)
            await asyncio.sleep(pause)
