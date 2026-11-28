"""The Voyage client against a fake HTTP transport: tests never call the real
Voyage (rules, 18)."""

import json
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager

import httpx
import pytest

from askit_api.embeddings.base import EmbeddingError
from askit_api.embeddings.voyage import VoyageEmbeddings

DIMENSIONS = 4

type Reply = Callable[[httpx.Request], httpx.Response]


def vectors_for(request: httpx.Request) -> httpx.Response:
    """Voyage's answer: one vector per text of the request, listed in reverse
    and tagged with its index. The vector of text i is [i, i, i, i]."""
    count = len(json.loads(request.content)["input"])
    data = [
        {"object": "embedding", "embedding": [float(index)] * DIMENSIONS, "index": index}
        for index in reversed(range(count))
    ]
    return httpx.Response(
        200,
        json={
            "object": "list",
            "data": data,
            "model": "voyage-4",
            "usage": {"total_tokens": 5 * count},
        },
    )


def answer_with(data: list[dict[str, object]]) -> Reply:
    body = {"object": "list", "data": data, "model": "voyage-4", "usage": {"total_tokens": 5}}
    return lambda _request: httpx.Response(200, json=body)


def status(code: int) -> Reply:
    return lambda _request: httpx.Response(code, json={"detail": "synthetic"})


def network_failure(request: httpx.Request) -> httpx.Response:
    raise httpx.ConnectError("synthetic", request=request)


class FakeVoyage:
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
async def voyage_client(fake: FakeVoyage) -> AsyncIterator[VoyageEmbeddings]:
    async with httpx.AsyncClient(transport=httpx.MockTransport(fake)) as http:
        yield VoyageEmbeddings(
            http, api_key="test-key", dimensions=DIMENSIONS, retry_delays=(0.0, 0.0, 0.0)
        )


async def test_asks_for_document_vectors_of_the_column_size() -> None:
    fake = FakeVoyage(vectors_for)

    async with voyage_client(fake) as voyage:
        await voyage.embed_documents(["La Terraza abre a mediodía."])

    request = fake.requests[0]
    assert str(request.url) == "https://api.voyageai.com/v1/embeddings"
    assert request.headers["Authorization"] == "Bearer test-key"
    assert json.loads(request.content) == {
        "input": ["La Terraza abre a mediodía."],
        "model": "voyage-4",
        "input_type": "document",
        "output_dimension": 4,
    }


async def test_asks_for_a_query_vector_for_a_question() -> None:
    fake = FakeVoyage(vectors_for)

    async with voyage_client(fake) as voyage:
        vector = await voyage.embed_query("¿Tienen opciones vegetarianas?")

    assert vector == [0.0] * 4
    assert json.loads(fake.requests[0].content) == {
        "input": ["¿Tienen opciones vegetarianas?"],
        "model": "voyage-4",
        "input_type": "query",
        "output_dimension": 4,
    }


async def test_asks_for_query_vectors_for_several_questions_in_batches() -> None:
    fake = FakeVoyage(vectors_for)
    questions = [f"¿Tienen el plato {number}?" for number in range(130)]

    async with voyage_client(fake) as voyage:
        vectors = await voyage.embed_queries(questions)

    payloads = [json.loads(request.content) for request in fake.requests]
    assert [payload["input"] for payload in payloads] == [questions[:128], questions[128:]]
    assert {payload["input_type"] for payload in payloads} == {"query"}
    assert vectors == [[float(index)] * 4 for index in range(128)] + [[0.0] * 4, [1.0] * 4]


async def test_rejects_a_question_answer_without_its_vector() -> None:
    fake = FakeVoyage(answer_with([]))

    async with voyage_client(fake) as voyage:
        with pytest.raises(EmbeddingError):
            await voyage.embed_query("¿Abren los lunes?")


async def test_sends_at_most_128_texts_per_request_and_keeps_their_order() -> None:
    fake = FakeVoyage(vectors_for)
    texts = [f"Plato {number}" for number in range(130)]

    async with voyage_client(fake) as voyage:
        vectors = await voyage.embed_documents(texts)

    assert [json.loads(request.content)["input"] for request in fake.requests] == [
        texts[:128],
        texts[128:],
    ]
    # Each request numbers its own texts from 0 (see vectors_for).
    assert vectors == [[float(index)] * 4 for index in range(128)] + [[0.0] * 4, [1.0] * 4]


async def test_sends_nothing_when_there_is_no_text() -> None:
    fake = FakeVoyage(vectors_for)

    async with voyage_client(fake) as voyage:
        vectors = await voyage.embed_documents([])

    assert vectors == []
    assert fake.requests == []


async def test_retries_rate_limits_server_errors_and_network_failures() -> None:
    fake = FakeVoyage(status(429), network_failure, status(503), vectors_for)

    async with voyage_client(fake) as voyage:
        vectors = await voyage.embed_documents(["Paella"])

    assert vectors == [[0.0] * 4]
    assert len(fake.requests) == 4


async def test_gives_up_when_the_last_retry_fails() -> None:
    fake = FakeVoyage(status(503))

    async with voyage_client(fake) as voyage:
        with pytest.raises(EmbeddingError):
            await voyage.embed_documents(["Paella"])

    assert len(fake.requests) == 4


@pytest.mark.parametrize("code", [400, 401])
async def test_never_retries_a_rejected_request(code: int) -> None:
    fake = FakeVoyage(status(code))

    async with voyage_client(fake) as voyage:
        with pytest.raises(EmbeddingError):
            await voyage.embed_documents(["Paella"])

    assert len(fake.requests) == 1


@pytest.mark.parametrize(
    "reply",
    [
        pytest.param(
            answer_with([{"object": "embedding", "embedding": [0.0] * 3, "index": 0}]),
            id="wrong-size",
        ),
        pytest.param(answer_with([]), id="missing-vector"),
        pytest.param(
            answer_with([{"object": "embedding", "embedding": [0.0] * 4, "index": 1}]),
            id="wrong-index",
        ),
        pytest.param(lambda _request: httpx.Response(200, text="<html>"), id="not-json"),
    ],
)
async def test_rejects_an_answer_that_does_not_match_the_texts(reply: Reply) -> None:
    fake = FakeVoyage(reply)

    async with voyage_client(fake) as voyage:
        with pytest.raises(EmbeddingError):
            await voyage.embed_documents(["Paella"])
