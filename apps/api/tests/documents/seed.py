"""Two businesses written directly as the owner role (no RLS), each with one
document and one chunk: the starting point of the isolation tests."""

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from askit_api.documents.constants import EMBEDDING_DIMENSIONS

ZERO_EMBEDDING = "[" + ",".join(["0"] * EMBEDDING_DIMENSIONS) + "]"


@dataclass(frozen=True)
class SeededBusiness:
    id: UUID
    document_id: UUID


async def seed_business(connection: AsyncConnection, owner_user_id: str) -> SeededBusiness:
    business_id = (
        await connection.execute(
            text("INSERT INTO businesses (owner_user_id) VALUES (:owner) RETURNING id"),
            {"owner": owner_user_id},
        )
    ).scalar_one()
    document_id = (
        await connection.execute(
            text(
                "INSERT INTO documents (business_id, file_name, format, source, size_bytes)"
                " VALUES (:business_id, 'menu.pdf', 'pdf', 'upload', 1024) RETURNING id"
            ),
            {"business_id": business_id},
        )
    ).scalar_one()
    await connection.execute(
        text(
            "INSERT INTO chunks (business_id, document_id, position, source_name, content,"
            " location, embedding, embedding_model) VALUES (:business_id, :document_id, 0,"
            " 'menu.pdf', 'Paella: 18 USD', CAST(:location AS jsonb),"
            " CAST(:embedding AS vector), 'voyage-4')"
        ),
        {
            "business_id": business_id,
            "document_id": document_id,
            "location": '{"kind": "page", "page": 1}',
            "embedding": ZERO_EMBEDDING,
        },
    )
    return SeededBusiness(id=business_id, document_id=document_id)
