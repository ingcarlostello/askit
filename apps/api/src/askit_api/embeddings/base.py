from collections.abc import Sequence
from typing import Protocol


class EmbeddingError(Exception):
    """The provider failed, or answered something unusable, after its own
    retries. Not part of the HTTP contract: processing tries the document again
    later (ADR 0003). The message names a status or a reason, never the text."""


class EmbeddingProvider(Protocol):
    """Turns text into vectors (rules, 2 and 17). Documents and questions must
    go through the same model, which every chunk records."""

    @property
    def model(self) -> str: ...

    async def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        """One vector per text, in the same order. Raises EmbeddingError."""
        ...

    async def embed_query(self, text: str) -> list[float]:
        """The vector of a question, made to be compared with the documents'
        vectors. Raises EmbeddingError."""
        ...

    async def embed_queries(self, texts: Sequence[str]) -> list[list[float]]:
        """The vectors of several questions, in the same order, each as
        `embed_query` gives it. Raises EmbeddingError."""
        ...
