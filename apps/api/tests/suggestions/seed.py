"""Businesses with ready documents and their passages, and sets of suggested
questions, written directly as the owner role (no RLS)."""

import json
from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from askit_api.suggestions.constants import SUGGESTIONS_PROMPT
from tests.documents.seed import ZERO_EMBEDDING

SUNDAYS = {"en": "Do you open on Sundays?", "es": "¿Abren los domingos?"}


async def seed_business(connection: AsyncConnection, owner_user_id: str) -> UUID:
    business_id: UUID = (
        await connection.execute(
            text("INSERT INTO businesses (owner_user_id) VALUES (:owner) RETURNING id"),
            {"owner": owner_user_id},
        )
    ).scalar_one()
    return business_id


async def seed_document(
    connection: AsyncConnection, business_id: UUID, file_name: str, passages: Sequence[str]
) -> UUID:
    """A ready document made of `passages`, in order."""
    document_id: UUID = (
        await connection.execute(
            text(
                "INSERT INTO documents (business_id, file_name, format, source, size_bytes,"
                " status, chunk_count) VALUES (:business_id, :file_name, 'md', 'upload', 1024,"
                " 'ready', :chunk_count) RETURNING id"
            ),
            {"business_id": business_id, "file_name": file_name, "chunk_count": len(passages)},
        )
    ).scalar_one()
    for position, content in enumerate(passages):
        await connection.execute(
            text(
                "INSERT INTO chunks (business_id, document_id, position, source_name, content,"
                " location, embedding, embedding_model) VALUES (:business_id, :document_id,"
                " :position, :file_name, :content, CAST(:location AS jsonb),"
                " CAST(:embedding AS vector), 'voyage-4')"
            ),
            {
                "business_id": business_id,
                "document_id": document_id,
                "position": position,
                "file_name": file_name,
                "content": content,
                "location": json.dumps({"kind": "document"}),
                "embedding": ZERO_EMBEDDING,
            },
        )
    return document_id


async def seed_suggestions(
    connection: AsyncConnection,
    business_id: UUID,
    *,
    fingerprint: str = "0" * 32,
    prompt_version: str = SUGGESTIONS_PROMPT,
    questions: Sequence[dict[str, str]] = (SUNDAYS,),
) -> UUID:
    """A set of suggested questions, as if the model had written it."""
    suggestions_id: UUID = (
        await connection.execute(
            text(
                "INSERT INTO suggested_questions (business_id, passages_fingerprint, questions,"
                " model, prompt_version, llm_calls, input_tokens, cached_input_tokens,"
                " output_tokens, cost_micro_usd, latency_ms) VALUES (:business_id, :fingerprint,"
                " CAST(:questions AS jsonb), 'deepseek-flash', :prompt_version, 1, 2000, 0, 120,"
                " 750, 2500) RETURNING id"
            ),
            {
                "business_id": business_id,
                "fingerprint": fingerprint,
                "prompt_version": prompt_version,
                "questions": json.dumps(list(questions)),
            },
        )
    ).scalar_one()
    return suggestions_id
