"""The DeepSeek client against a fake HTTP transport: tests never call the real
DeepSeek (rules, 18)."""

import json
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager

import httpx
import pytest

from askit_api.llm.base import LlmCompletion, LlmError
from askit_api.llm.deepseek import DeepSeekLlm

type Reply = Callable[[httpx.Request], httpx.Response]

ANSWER = '{"answer": "Sí, cuatro platos.", "answerable": true}'


def completion(content: str | None = ANSWER, *, finish_reason: str = "stop") -> Reply:
    """DeepSeek's answer to a non-streaming chat request."""
    body = {
        "id": "synthetic",
        "object": "chat.completion",
        "created": 0,
        "model": "deepseek-flash",
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": finish_reason,
            }
        ],
        "usage": {
            "prompt_tokens": 1300,
            "completion_tokens": 120,
            "total_tokens": 1420,
            "prompt_cache_hit_tokens": 1024,
            "prompt_cache_miss_tokens": 276,
        },
    }
    return lambda _request: httpx.Response(200, json=body)


def answer_with(body: object) -> Reply:
    return lambda _request: httpx.Response(200, json=body)


def status(code: int) -> Reply:
    return lambda _request: httpx.Response(code, json={"error": {"message": "synthetic"}})


def network_failure(request: httpx.Request) -> httpx.Response:
    raise httpx.ConnectError("synthetic", request=request)


class FakeDeepSeek:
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
async def deepseek_client(fake: FakeDeepSeek) -> AsyncIterator[DeepSeekLlm]:
    async with httpx.AsyncClient(transport=httpx.MockTransport(fake)) as http:
        yield DeepSeekLlm(http, api_key="test-key", model="deepseek-flash", retry_delays=(0.0, 0.0))


async def ask(llm: DeepSeekLlm) -> LlmCompletion:
    return await llm.complete_json(
        system="Answer in json.", user="¿Tienen opciones vegetarianas?", max_tokens=800
    )


async def test_asks_for_json_without_thinking() -> None:
    fake = FakeDeepSeek(completion())

    async with deepseek_client(fake) as llm:
        await ask(llm)

    request = fake.requests[0]
    assert str(request.url) == "https://api.deepseek.com/chat/completions"
    assert request.headers["Authorization"] == "Bearer test-key"
    assert json.loads(request.content) == {
        "model": "deepseek-flash",
        "messages": [
            {"role": "system", "content": "Answer in json."},
            {"role": "user", "content": "¿Tienen opciones vegetarianas?"},
        ],
        "response_format": {"type": "json_object"},
        "thinking": {"type": "disabled"},
        "max_tokens": 800,
        "temperature": 0.0,
    }


async def test_returns_the_answer_with_its_model_and_tokens() -> None:
    fake = FakeDeepSeek(completion())

    async with deepseek_client(fake) as llm:
        result = await ask(llm)

    assert (result.content, result.model, result.finish_reason) == (
        ANSWER,
        "deepseek-flash",
        "stop",
    )
    assert (result.input_tokens, result.cached_input_tokens, result.output_tokens) == (
        1300,
        1024,
        120,
    )
    assert result.latency_ms >= 0


async def test_leaves_a_blank_or_cut_answer_to_the_caller() -> None:
    """JSON mode can answer blank, and max_tokens can cut an answer off. The
    caller's validation decides what to do (rules, 17), so neither fails here."""
    fake = FakeDeepSeek(completion(None), completion('{"answer": "Sí', finish_reason="length"))

    async with deepseek_client(fake) as llm:
        blank = await ask(llm)
        cut = await ask(llm)

    assert blank.content == ""
    assert (cut.content, cut.finish_reason) == ('{"answer": "Sí', "length")


async def test_retries_rate_limits_server_errors_and_network_failures() -> None:
    fake = FakeDeepSeek(status(429), network_failure, completion())

    async with deepseek_client(fake) as llm:
        result = await ask(llm)

    assert result.content == ANSWER
    assert len(fake.requests) == 3


async def test_gives_up_when_the_last_retry_fails() -> None:
    fake = FakeDeepSeek(status(503))

    async with deepseek_client(fake) as llm:
        with pytest.raises(LlmError):
            await ask(llm)

    assert len(fake.requests) == 3


@pytest.mark.parametrize("code", [400, 401, 402, 422])
async def test_never_retries_a_rejected_request(code: int) -> None:
    """402 means the prepaid balance ran out: trying again can't help."""
    fake = FakeDeepSeek(status(code))

    async with deepseek_client(fake) as llm:
        with pytest.raises(LlmError):
            await ask(llm)

    assert len(fake.requests) == 1


@pytest.mark.parametrize(
    "reply",
    [
        pytest.param(lambda _request: httpx.Response(200, text="<html>"), id="not-json"),
        pytest.param(
            answer_with(
                {
                    "model": "deepseek-flash",
                    "choices": [],
                    "usage": {"prompt_tokens": 1, "completion_tokens": 0},
                }
            ),
            id="no-choices",
        ),
        pytest.param(
            answer_with(
                {
                    "model": "deepseek-flash",
                    "choices": [{"message": {"content": ANSWER}, "finish_reason": "stop"}],
                }
            ),
            id="no-usage",
        ),
    ],
)
async def test_rejects_an_answer_that_is_not_a_completion(reply: Reply) -> None:
    fake = FakeDeepSeek(reply)

    async with deepseek_client(fake) as llm:
        with pytest.raises(LlmError):
            await ask(llm)
