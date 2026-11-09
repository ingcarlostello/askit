"""The similarity search, written by hand with SQLAlchemy Core (plan, 7.2). It
filters by business inside the query, on top of Row-Level Security (rules, 16),
and compares the question with every passage of the business, with no vector
index (ADR 0006)."""

from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.documents.models import Chunk, Document


@dataclass(frozen=True)
class RetrievedChunk:
    """A passage found for a question, with what its citation shows."""

    id: UUID
    document_id: UUID
    source_name: str
    # The document's format ("pdf", "md"…), as the database stores it.
    format: str
    location: dict[str, str | int]
    content: str
    # Cosine similarity with the question: close to 1 when they mean the
    # same, close to 0 when they're unrelated.
    score: float


async def search_chunks(
    session: AsyncSession,
    business_id: UUID,
    query_embedding: Sequence[float],
    *,
    embedding_model: str,
    top_k: int,
) -> list[RetrievedChunk]:
    """The business's `top_k` passages closest to the question, closest first.
    Only passages embedded with the question's model can be compared with it."""
    distance = Chunk.embedding.cosine_distance(query_embedding)
    statement = (
        select(
            Chunk.id,
            Chunk.document_id,
            Chunk.source_name,
            Document.format,
            Chunk.location,
            Chunk.content,
            distance.label("distance"),
        )
        .join(
            Document,
            and_(Document.business_id == Chunk.business_id, Document.id == Chunk.document_id),
        )
        .where(Chunk.business_id == business_id, Chunk.embedding_model == embedding_model)
        # The id breaks ties, so the same question always gets the same passages.
        .order_by(distance, Chunk.id)
        .limit(top_k)
    )
    rows = (await session.execute(statement)).all()
    return [
        RetrievedChunk(
            id=row.id,
            document_id=row.document_id,
            source_name=row.source_name,
            format=row.format,
            location=row.location,
            content=row.content,
            score=1.0 - row.distance,
        )
        for row in rows
    ]
