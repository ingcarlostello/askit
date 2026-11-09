"""Passages whose vectors point in known directions, written directly as the
owner role (no RLS), so a test knows which one is closest to the question."""

import json
import math
from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from askit_api.documents.constants import EMBEDDING_DIMENSIONS
from tests.conftest import FakeEmbeddings

# The fake's model, so the retrieval service compares its questions with them.
MODEL = FakeEmbeddings.model


def vector(*weights: float) -> list[float]:
    """A unit vector with `weights` as its first components and 0 after them."""
    norm = math.sqrt(sum(weight * weight for weight in weights))
    return [weight / norm for weight in weights] + [0.0] * (EMBEDDING_DIMENSIONS - len(weights))


# Its cosine similarity is 0.894 with vector(1), 0.447 with vector(0, 1) and 0
# with vector(0, 0, 1).
QUESTION = vector(1.0, 0.5)


@dataclass(frozen=True)
class Passage:
    content: str
    embedding: list[float]
    model: str = MODEL


@dataclass(frozen=True)
class SeededPassages:
    business_id: UUID
    document_id: UUID
    # Each passage's chunk id, by its content.
    chunk_ids: dict[str, UUID]


@dataclass(frozen=True)
class Catalog:
    a: SeededPassages
    b: SeededPassages


async def seed_passages(
    connection: AsyncConnection, owner_user_id: str, passages: Sequence[Passage]
) -> SeededPassages:
    """A business with one ready document made of `passages`, in order."""
    business_id = (
        await connection.execute(
            text("INSERT INTO businesses (owner_user_id) VALUES (:owner) RETURNING id"),
            {"owner": owner_user_id},
        )
    ).scalar_one()
    document_id = (
        await connection.execute(
            text(
                "INSERT INTO documents (business_id, file_name, format, source, size_bytes,"
                " status, chunk_count) VALUES (:business_id, 'carta.md', 'md', 'upload', 1024,"
                " 'ready', :chunk_count) RETURNING id"
            ),
            {"business_id": business_id, "chunk_count": len(passages)},
        )
    ).scalar_one()
    chunk_ids: dict[str, UUID] = {}
    for position, passage in enumerate(passages):
        chunk_ids[passage.content] = (
            await connection.execute(
                text(
                    "INSERT INTO chunks (business_id, document_id, position, source_name,"
                    " content, location, embedding, embedding_model) VALUES (:business_id,"
                    " :document_id, :position, 'carta.md', :content, CAST(:location AS jsonb),"
                    " CAST(:embedding AS vector), :model) RETURNING id"
                ),
                {
                    "business_id": business_id,
                    "document_id": document_id,
                    "position": position,
                    "content": passage.content,
                    "location": json.dumps({"kind": "section", "section": passage.content}),
                    "embedding": "[" + ",".join(str(value) for value in passage.embedding) + "]",
                    "model": passage.model,
                },
            )
        ).scalar_one()
    return SeededPassages(business_id=business_id, document_id=document_id, chunk_ids=chunk_ids)
