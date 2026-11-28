"""Voyage AI over its HTTP API: the only module that talks to Voyage (rules, 8)."""

import asyncio
import logging
from collections.abc import Sequence
from itertools import batched
from typing import Final, Literal

import httpx
from pydantic import BaseModel, ValidationError

from askit_api.embeddings.base import EmbeddingError

logger = logging.getLogger(__name__)

EMBEDDINGS_URL: Final = "https://api.voyageai.com/v1/embeddings"
# Documents and questions go through the same model (plan, 7.1).
MODEL: Final = "voyage-4"
# Voyage takes up to 1,000 texts and 320K tokens per request with voyage-4;
# 128 chunks of at most 1,500 characters stay far below both.
TEXTS_PER_REQUEST: Final = 128
# Pauses, in seconds, before retrying a rate limit, a server error or a network
# failure. Rate limits are per minute.
RETRY_DELAYS: Final = (2.0, 10.0, 30.0)
RETRYABLE_STATUSES: Final = frozenset({429, 500, 502, 503, 504})
TIMEOUT: Final = httpx.Timeout(60.0, connect=5.0)

# Voyage adds a different retrieval prompt to documents and to questions, so a
# question lands close to the passages that answer it.
type InputType = Literal["document", "query"]


class _Embedding(BaseModel):
    index: int
    embedding: list[float]


class _Usage(BaseModel):
    total_tokens: int


class _EmbeddingsResponse(BaseModel):
    """The part of Voyage's answer that Askit uses, validated (rules, 7)."""

    data: list[_Embedding]
    usage: _Usage


class VoyageEmbeddings:
    def __init__(
        self,
        client: httpx.AsyncClient,
        *,
        api_key: str,
        dimensions: int,
        retry_delays: Sequence[float] = RETRY_DELAYS,
    ) -> None:
        self._client = client
        self._headers = {"Authorization": f"Bearer {api_key}"}
        self._dimensions = dimensions
        self._retry_delays = retry_delays

    @property
    def model(self) -> str:
        return MODEL

    async def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        return await self._embed_all(texts, "document")

    async def embed_query(self, text: str) -> list[float]:
        (vector,) = await self._embed((text,), "query")
        return vector

    async def embed_queries(self, texts: Sequence[str]) -> list[list[float]]:
        return await self._embed_all(texts, "query")

    async def _embed_all(self, texts: Sequence[str], input_type: InputType) -> list[list[float]]:
        # One request at a time: gentler on the rate limits than all at once.
        vectors: list[list[float]] = []
        for batch in batched(texts, TEXTS_PER_REQUEST, strict=False):
            vectors.extend(await self._embed(batch, input_type))
        return vectors

    async def _embed(self, texts: tuple[str, ...], input_type: InputType) -> list[list[float]]:
        response = await self._post(
            {
                "input": list(texts),
                "model": MODEL,
                "input_type": input_type,
                "output_dimension": self._dimensions,
            }
        )
        try:
            body = _EmbeddingsResponse.model_validate_json(response.content)
        except ValidationError as error:
            raise EmbeddingError("invalid response") from error
        items = sorted(body.data, key=lambda item: item.index)
        if [item.index for item in items] != list(range(len(texts))) or any(
            len(item.embedding) != self._dimensions for item in items
        ):
            raise EmbeddingError("response does not match the texts")
        logger.info(
            "voyage_embeddings input_type=%s texts=%s tokens=%s",
            input_type,
            len(texts),
            body.usage.total_tokens,
        )
        return [item.embedding for item in items]

    async def _post(self, payload: dict[str, object]) -> httpx.Response:
        """Retries rate limits, server errors and network failures after each
        pause; any other rejection (a bad key, an invalid request) fails at once."""
        pauses = list(self._retry_delays)
        while True:
            try:
                response = await self._client.post(
                    EMBEDDINGS_URL, json=payload, headers=self._headers, timeout=TIMEOUT
                )
            except httpx.TransportError as error:
                reason = type(error).__name__
            else:
                if response.is_success:
                    return response
                reason = f"status {response.status_code}"
                if response.status_code not in RETRYABLE_STATUSES:
                    raise EmbeddingError(reason)
            if not pauses:
                raise EmbeddingError(reason)
            pause = pauses.pop(0)
            logger.warning("voyage_retry reason=%s pause_seconds=%s", reason, pause)
            await asyncio.sleep(pause)
