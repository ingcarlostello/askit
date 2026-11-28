"""Every function takes the business explicitly and filters by it in SQL, on
top of Row-Level Security (rules, 16)."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy import and_, delete, func, insert, or_, select, text, update
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.documents.constants import PROCESSING_FAILED
from askit_api.documents.models import Chunk, Document
from askit_api.documents.schemas import DocumentStatus


@dataclass(frozen=True)
class ClaimedDocument:
    """A document a processing run has taken. `started_at` tells this run
    from any later one (ADR 0003)."""

    business_id: UUID
    document_id: UUID
    file_name: str
    format: str
    attempt: int
    started_at: datetime


@dataclass(frozen=True)
class NewChunk:
    position: int
    content: str
    location: dict[str, object]
    embedding: list[float]


async def lock_storage(session: AsyncSession, business_id: UUID) -> None:
    """Until the transaction ends, other uploads of this business wait here, so
    two at once can't both pass the storage check."""
    await session.execute(
        text("SELECT pg_advisory_xact_lock(hashtextextended(:key, 0))"),
        {"key": f"storage:{business_id}"},
    )


async def storage_used(session: AsyncSession, business_id: UUID) -> int:
    statement = select(func.coalesce(func.sum(Document.size_bytes), 0)).where(
        Document.business_id == business_id
    )
    return int((await session.execute(statement)).scalar_one())


async def has_ready_document(session: AsyncSession, business_id: UUID) -> bool:
    statement = select(
        select(Document.id)
        .where(Document.business_id == business_id, Document.status == "ready")
        .exists()
    )
    return bool(await session.scalar(statement))


async def list_documents(session: AsyncSession, business_id: UUID) -> list[Document]:
    statement = (
        select(Document)
        .where(Document.business_id == business_id)
        .order_by(Document.created_at.desc(), Document.id)
    )
    return list((await session.scalars(statement)).all())


@dataclass(frozen=True)
class Passage:
    """A passage as an export shows it: never its vector."""

    document_id: UUID
    position: int
    source_name: str
    location: dict[str, str | int]
    content: str


async def list_passages(session: AsyncSession, business_id: UUID) -> list[Passage]:
    """Every passage of the business, by document and position."""
    statement = (
        select(Chunk.document_id, Chunk.position, Chunk.source_name, Chunk.location, Chunk.content)
        .where(Chunk.business_id == business_id)
        .order_by(Chunk.document_id, Chunk.position)
    )
    return [
        Passage(
            document_id=row.document_id,
            position=row.position,
            source_name=row.source_name,
            location=row.location,
            content=row.content,
        )
        for row in await session.execute(statement)
    ]


async def find_document(
    session: AsyncSession, business_id: UUID, document_id: UUID, *, for_update: bool = False
) -> Document | None:
    statement = select(Document).where(
        Document.business_id == business_id, Document.id == document_id
    )
    if for_update:
        statement = statement.with_for_update()
    return (await session.scalars(statement)).one_or_none()


async def add_document(session: AsyncSession, document: Document) -> Document:
    session.add(document)
    # Flushing gets the id and timestamps the storage key needs.
    await session.flush()
    await session.refresh(document)
    return document


async def delete_document(session: AsyncSession, document: Document) -> None:
    """Its chunks go with it (ON DELETE CASCADE)."""
    await session.delete(document)
    await session.flush()


async def delete_chunks(session: AsyncSession, business_id: UUID, document_id: UUID) -> None:
    await session.execute(
        delete(Chunk).where(Chunk.business_id == business_id, Chunk.document_id == document_id)
    )


async def claim_document(
    session: AsyncSession, business_id: UUID, document_id: UUID
) -> ClaimedDocument | None:
    """Moves a pending document to processing and counts the attempt. None if
    it isn't pending: deleted, already done, or taken by another run."""
    statement = (
        update(Document)
        .where(
            Document.business_id == business_id,
            Document.id == document_id,
            Document.status == "pending",
        )
        .values(
            status="processing",
            processing_started_at=func.now(),
            processing_attempts=Document.processing_attempts + 1,
        )
        .returning(Document)
    )
    document = (await session.scalars(statement)).one_or_none()
    # A processing document always has a start time (CHECK constraint).
    if document is None or document.processing_started_at is None:
        return None
    return ClaimedDocument(
        business_id=business_id,
        document_id=document_id,
        file_name=document.file_name,
        format=document.format,
        attempt=document.processing_attempts,
        started_at=document.processing_started_at,
    )


async def queue_ready_documents(session: AsyncSession, business_id: UUID) -> list[UUID]:
    """Queues every ready document to be built again. Its chunks stay, and keep
    answering, until the new ones replace them."""
    statement = (
        update(Document)
        .where(Document.business_id == business_id, Document.status == "ready")
        .values(status="pending", processing_attempts=0, updated_at=func.now())
        .returning(Document.id)
    )
    return list((await session.scalars(statement)).all())


async def end_claim(
    session: AsyncSession,
    claim: ClaimedDocument,
    status: DocumentStatus,
    *,
    error_code: str | None = None,
    chunk_count: int = 0,
) -> bool:
    """Ends the run with `status` only if its claim still holds: the document
    wasn't replaced, deleted or taken by a later run since. Returns whether it
    did; the row then stays locked until the transaction ends."""
    statement = (
        update(Document)
        .where(
            Document.business_id == claim.business_id,
            Document.id == claim.document_id,
            Document.status == "processing",
            Document.processing_started_at == claim.started_at,
        )
        .values(
            status=status,
            error_code=error_code,
            chunk_count=chunk_count,
            processing_started_at=None,
        )
        .returning(Document.id)
    )
    return (await session.execute(statement)).first() is not None


async def replace_chunks(
    session: AsyncSession,
    claim: ClaimedDocument,
    chunks: Sequence[NewChunk],
    *,
    embedding_model: str,
) -> None:
    """Swaps the document's chunks for new ones in the caller's transaction, so
    questions find the old set or the new one, never a mix."""
    await delete_chunks(session, claim.business_id, claim.document_id)
    await session.execute(
        insert(Chunk),
        [
            {
                "business_id": claim.business_id,
                "document_id": claim.document_id,
                "position": chunk.position,
                "source_name": claim.file_name,
                "content": chunk.content,
                "location": chunk.location,
                "embedding": chunk.embedding,
                "embedding_model": embedding_model,
            }
            for chunk in chunks
        ],
    )


async def fail_stuck_documents(
    session: AsyncSession, business_id: UUID, *, running_for: timedelta, max_attempts: int
) -> list[UUID]:
    """Ends in error the documents whose last run died with no attempts left."""
    statement = (
        update(Document)
        .where(
            Document.business_id == business_id,
            Document.status == "processing",
            Document.processing_started_at < func.now() - running_for,
            Document.processing_attempts >= max_attempts,
        )
        .values(status="error", error_code=PROCESSING_FAILED, processing_started_at=None)
        .returning(Document.id)
    )
    return list((await session.scalars(statement)).all())


async def requeue_stuck_documents(
    session: AsyncSession,
    business_id: UUID,
    *,
    queued_for: timedelta,
    running_for: timedelta,
    max_attempts: int,
) -> list[UUID]:
    """Queues again the documents whose task never ran (lost in a restart, or
    waiting for another attempt) and those whose run died with attempts left.
    Their time in the queue starts again, so they aren't picked twice in a row."""
    is_lost_in_queue = and_(
        Document.status == "pending", Document.updated_at < func.now() - queued_for
    )
    is_dead_run = and_(
        Document.status == "processing",
        Document.processing_started_at < func.now() - running_for,
        Document.processing_attempts < max_attempts,
    )
    statement = (
        update(Document)
        .where(Document.business_id == business_id, or_(is_lost_in_queue, is_dead_run))
        .values(status="pending", processing_started_at=None, updated_at=func.now())
        .returning(Document.id)
    )
    return list((await session.scalars(statement)).all())
