from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.embeddings.base import EmbeddingProvider
from askit_api.retrieval import repository
from askit_api.retrieval.constants import DEFAULT_TOP_K
from askit_api.retrieval.repository import RetrievedChunk


class RetrievalService:
    """Finds the passages of a business that can answer a question (plan,
    Phase 5). The session must already be bound to that business (ADR 0001)."""

    def __init__(self, session: AsyncSession, embeddings: EmbeddingProvider) -> None:
        self._session = session
        self._embeddings = embeddings

    async def retrieve(
        self, business_id: UUID, question: str, *, top_k: int = DEFAULT_TOP_K
    ) -> list[RetrievedChunk]:
        """Closest first. Raises EmbeddingError if the question can't be embedded."""
        embedding = await self._embeddings.embed_query(question)
        return await repository.search_chunks(
            self._session,
            business_id,
            embedding,
            embedding_model=self._embeddings.model,
            top_k=top_k,
        )
