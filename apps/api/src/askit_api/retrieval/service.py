import time
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.embeddings.base import EmbeddingProvider
from askit_api.retrieval import repository
from askit_api.retrieval.constants import DEFAULT_TOP_K
from askit_api.retrieval.repository import RetrievedChunk


@dataclass(frozen=True)
class Retrieval:
    """The passages found for a question, closest first, and how long each step
    took, in milliseconds (plan, Phase 7)."""

    passages: list[RetrievedChunk]
    # The question's vector and its model: uncovered questions are grouped
    # with it (plan, 8.5a2).
    embedding: list[float]
    embedding_model: str
    embedding_ms: int
    search_ms: int


class RetrievalService:
    """Finds the passages of a business that can answer a question (plan,
    Phase 5). The session must already be bound to that business (ADR 0001)."""

    def __init__(self, session: AsyncSession, embeddings: EmbeddingProvider) -> None:
        self._session = session
        self._embeddings = embeddings

    async def retrieve(
        self, business_id: UUID, question: str, *, top_k: int = DEFAULT_TOP_K
    ) -> Retrieval:
        """Raises EmbeddingError if the question can't be embedded."""
        started = time.perf_counter()
        embedding = await self._embeddings.embed_query(question)
        embedded = time.perf_counter()
        passages = await repository.search_chunks(
            self._session,
            business_id,
            embedding,
            embedding_model=self._embeddings.model,
            top_k=top_k,
        )
        return Retrieval(
            passages=passages,
            embedding=embedding,
            embedding_model=self._embeddings.model,
            embedding_ms=elapsed_ms(started, embedded),
            search_ms=elapsed_ms(embedded, time.perf_counter()),
        )


def elapsed_ms(start: float, end: float) -> int:
    """The time between two `time.perf_counter()` readings, in milliseconds."""
    return round((end - start) * 1000)
