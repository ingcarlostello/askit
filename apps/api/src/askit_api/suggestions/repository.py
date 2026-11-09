"""Every function takes the business explicitly and filters by it in SQL, on
top of Row-Level Security (rules, 16)."""

from uuid import UUID

from sqlalchemy import Text, cast, func, literal_column, select
from sqlalchemy.dialects.postgresql import aggregate_order_by
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.documents.models import Chunk
from askit_api.suggestions.helpers import SamplePassage
from askit_api.suggestions.models import SuggestedQuestions


async def passages_fingerprint(session: AsyncSession, business_id: UUID) -> str | None:
    """Changes whenever the passages the assistant answers from change: a
    document ready, replaced or deleted. None when the business has none."""
    chunk_ids = func.string_agg(
        cast(Chunk.id, Text), aggregate_order_by(literal_column("','"), Chunk.id)
    )
    statement = select(func.md5(chunk_ids)).where(Chunk.business_id == business_id)
    fingerprint: str | None = await session.scalar(statement)
    return fingerprint


async def sample_passages(
    session: AsyncSession, business_id: UUID, *, limit: int
) -> list[SamplePassage]:
    """The first passage of each document, then the second of each, and so on,
    the most recently processed documents first."""
    statement = (
        select(Chunk.source_name, Chunk.content)
        .where(Chunk.business_id == business_id)
        .order_by(Chunk.position, Chunk.created_at.desc(), Chunk.document_id)
        .limit(limit)
    )
    rows = (await session.execute(statement)).all()
    return [SamplePassage(source_name=row.source_name, content=row.content) for row in rows]


async def find_suggestions(
    session: AsyncSession, business_id: UUID, *, fingerprint: str, prompt_version: str
) -> SuggestedQuestions | None:
    """The newest set written for these passages with this prompt, if any."""
    statement = (
        select(SuggestedQuestions)
        .where(
            SuggestedQuestions.business_id == business_id,
            SuggestedQuestions.passages_fingerprint == fingerprint,
            SuggestedQuestions.prompt_version == prompt_version,
        )
        .order_by(SuggestedQuestions.created_at.desc(), SuggestedQuestions.id.desc())
        .limit(1)
    )
    return (await session.scalars(statement)).one_or_none()


async def add_suggestions(session: AsyncSession, suggestions: SuggestedQuestions) -> None:
    session.add(suggestions)
    await session.flush()
