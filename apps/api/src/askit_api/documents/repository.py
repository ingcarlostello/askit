"""Every function takes the business explicitly and filters by it in SQL, on
top of Row-Level Security (rules, 16)."""

from uuid import UUID

from sqlalchemy import delete, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.documents.models import Chunk, Document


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


async def list_documents(session: AsyncSession, business_id: UUID) -> list[Document]:
    statement = (
        select(Document)
        .where(Document.business_id == business_id)
        .order_by(Document.created_at.desc(), Document.id)
    )
    return list((await session.scalars(statement)).all())


async def find_document(
    session: AsyncSession, business_id: UUID, document_id: UUID
) -> Document | None:
    statement = select(Document).where(
        Document.business_id == business_id, Document.id == document_id
    )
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
