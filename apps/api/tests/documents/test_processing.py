"""The background task, run directly the way the API schedules it: as
askit_app, so Row-Level Security applies, with fakes for R2 and Voyage."""

import asyncio
from dataclasses import dataclass
from uuid import UUID

import pytest
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.core.db import create_session_factory
from askit_api.documents.constants import MAX_PROCESSING_ATTEMPTS
from askit_api.documents.helpers import storage_key
from askit_api.documents.models import Chunk, Document
from askit_api.documents.processing import DocumentProcessor
from askit_api.embeddings.base import EmbeddingError
from tests.conftest import FakeEmbeddings, InMemoryStorage
from tests.ingestion.builders import make_pdf

pytestmark = pytest.mark.db

# Page 2 has no text, so the chunks come from pages 1 and 3.
MENU = make_pdf([["Carta de primavera", "Paella 18 USD"], [], ["Postres"]])


@dataclass(frozen=True)
class Stored:
    business_id: UUID
    document_id: UUID


async def store_document(
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    data: bytes = MENU,
    *,
    owner: str = "user_owner_a",
    attempts: int = 0,
) -> Stored:
    """A pending PDF and its original, as an upload leaves them (sub-phase 4c)."""
    async with db_engine.begin() as connection:
        business_id = (
            await connection.execute(
                text(
                    "INSERT INTO businesses (owner_user_id) VALUES (:owner)"
                    " ON CONFLICT (owner_user_id) DO UPDATE SET owner_user_id = :owner"
                    " RETURNING id"
                ),
                {"owner": owner},
            )
        ).scalar_one()
        document_id = (
            await connection.execute(
                text(
                    "INSERT INTO documents (business_id, file_name, format, source, size_bytes,"
                    " processing_attempts) VALUES (:business_id, 'carta.pdf', 'pdf', 'upload',"
                    " :size, :attempts) RETURNING id"
                ),
                {"business_id": business_id, "size": len(data), "attempts": attempts},
            )
        ).scalar_one()
    storage.objects[storage_key(business_id, document_id)] = data
    return Stored(business_id, document_id)


async def load_document(db_engine: AsyncEngine, document_id: UUID) -> Document | None:
    async with create_session_factory(db_engine)() as session:
        return await session.get(Document, document_id)


async def load_chunks(db_engine: AsyncEngine, document_id: UUID) -> list[Chunk]:
    async with create_session_factory(db_engine)() as session:
        statement = select(Chunk).where(Chunk.document_id == document_id).order_by(Chunk.position)
        return list((await session.scalars(statement)).all())


async def run_sql(db_engine: AsyncEngine, sql: str, document_id: UUID) -> None:
    async with db_engine.begin() as connection:
        await connection.execute(text(sql), {"id": document_id})


async def test_turns_a_pending_document_into_chunks_with_their_embeddings(
    db_engine: AsyncEngine, storage: InMemoryStorage, processor: DocumentProcessor
) -> None:
    stored = await store_document(db_engine, storage)

    await processor.process(stored.business_id, stored.document_id)

    document = await load_document(db_engine, stored.document_id)
    assert document is not None
    assert (document.status, document.error_code, document.chunk_count) == ("ready", None, 2)
    assert (document.processing_attempts, document.processing_started_at) == (1, None)
    chunks = await load_chunks(db_engine, stored.document_id)
    assert [(chunk.position, chunk.content, chunk.location) for chunk in chunks] == [
        (0, "Carta de primavera\nPaella 18 USD", {"kind": "page", "page": 1}),
        (1, "Postres", {"kind": "page", "page": 3}),
    ]
    assert {(chunk.business_id, chunk.source_name, chunk.embedding_model) for chunk in chunks} == {
        (stored.business_id, "carta.pdf", "fake-embeddings")
    }
    # The fake's vector repeats the length of the text (tests/conftest.py).
    assert [(chunk.embedding[0], len(chunk.embedding)) for chunk in chunks] == [
        (32.0, 1024),
        (7.0, 1024),
    ]


async def test_a_second_run_leaves_a_ready_document_as_it_is(
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    embeddings: FakeEmbeddings,
    processor: DocumentProcessor,
) -> None:
    stored = await store_document(db_engine, storage)
    await processor.process(stored.business_id, stored.document_id)
    first_ids = [chunk.id for chunk in await load_chunks(db_engine, stored.document_id)]

    await processor.process(stored.business_id, stored.document_id)

    assert [chunk.id for chunk in await load_chunks(db_engine, stored.document_id)] == first_ids
    assert len(embeddings.calls) == 1


async def test_two_runs_at_once_process_the_document_once(
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    embeddings: FakeEmbeddings,
    processor: DocumentProcessor,
) -> None:
    stored = await store_document(db_engine, storage)

    await asyncio.gather(
        processor.process(stored.business_id, stored.document_id),
        processor.process(stored.business_id, stored.document_id),
    )

    assert len(embeddings.calls) == 1
    assert len(await load_chunks(db_engine, stored.document_id)) == 2


async def test_a_document_queued_again_gets_its_chunks_rebuilt_not_duplicated(
    db_engine: AsyncEngine, storage: InMemoryStorage, processor: DocumentProcessor
) -> None:
    stored = await store_document(db_engine, storage)
    await processor.process(stored.business_id, stored.document_id)
    # How a re-index would queue it: its current chunks still answer meanwhile.
    await run_sql(
        db_engine, "UPDATE documents SET status = 'pending' WHERE id = :id", stored.document_id
    )

    await processor.process(stored.business_id, stored.document_id)

    chunks = await load_chunks(db_engine, stored.document_id)
    assert [(chunk.position, chunk.content) for chunk in chunks] == [
        (0, "Carta de primavera\nPaella 18 USD"),
        (1, "Postres"),
    ]


async def test_reindex_rebuilds_only_the_ready_documents_of_that_business(
    db_engine: AsyncEngine, storage: InMemoryStorage, processor: DocumentProcessor
) -> None:
    ready = await store_document(db_engine, storage)
    broken = await store_document(db_engine, storage, b"%PDF-1.4 broken")
    other = await store_document(db_engine, storage, owner="user_owner_b")
    for stored in (ready, broken, other):
        await processor.process(stored.business_id, stored.document_id)
    ready_before = [chunk.id for chunk in await load_chunks(db_engine, ready.document_id)]
    other_before = [chunk.id for chunk in await load_chunks(db_engine, other.document_id)]

    assert await processor.reindex(ready.business_id) == 1

    document = await load_document(db_engine, ready.document_id)
    assert document is not None
    assert (document.status, document.chunk_count, document.processing_attempts) == ("ready", 2, 1)
    assert set(ready_before).isdisjoint(
        chunk.id for chunk in await load_chunks(db_engine, ready.document_id)
    )
    assert [chunk.id for chunk in await load_chunks(db_engine, other.document_id)] == other_before
    failed = await load_document(db_engine, broken.document_id)
    assert failed is not None
    assert (failed.status, failed.processing_attempts) == ("error", 1)


@pytest.mark.parametrize(
    ("data", "code"),
    [
        pytest.param(make_pdf([[]]), "NO_EXTRACTABLE_TEXT", id="scanned"),
        pytest.param(b"%PDF-1.4 broken", "FILE_UNREADABLE", id="damaged"),
    ],
)
async def test_a_file_that_cannot_be_read_ends_in_error_at_the_first_attempt(
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    embeddings: FakeEmbeddings,
    processor: DocumentProcessor,
    data: bytes,
    code: str,
) -> None:
    stored = await store_document(db_engine, storage, data)

    await processor.process(stored.business_id, stored.document_id)

    document = await load_document(db_engine, stored.document_id)
    assert document is not None
    assert (document.status, document.error_code, document.processing_attempts) == (
        "error",
        code,
        1,
    )
    assert embeddings.calls == []
    assert await load_chunks(db_engine, stored.document_id) == []


async def test_a_passing_failure_puts_the_document_back_in_the_queue(
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    embeddings: FakeEmbeddings,
    processor: DocumentProcessor,
) -> None:
    stored = await store_document(db_engine, storage)
    embeddings.error = EmbeddingError("status 503")

    await processor.process(stored.business_id, stored.document_id)

    document = await load_document(db_engine, stored.document_id)
    assert document is not None
    assert (document.status, document.error_code, document.processing_attempts) == (
        "pending",
        None,
        1,
    )
    # Its time in the queue starts again, so the retry waits a little.
    assert document.updated_at > document.created_at
    assert await load_chunks(db_engine, stored.document_id) == []


async def test_a_failure_on_the_last_attempt_ends_in_error(
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    embeddings: FakeEmbeddings,
    processor: DocumentProcessor,
) -> None:
    stored = await store_document(db_engine, storage, attempts=MAX_PROCESSING_ATTEMPTS - 1)
    embeddings.error = EmbeddingError("status 503")

    await processor.process(stored.business_id, stored.document_id)

    document = await load_document(db_engine, stored.document_id)
    assert document is not None
    assert (document.status, document.error_code, document.processing_attempts) == (
        "error",
        "PROCESSING_FAILED",
        MAX_PROCESSING_ATTEMPTS,
    )


async def test_an_outage_is_reported_to_sentry_and_an_unreadable_file_is_not(
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    embeddings: FakeEmbeddings,
    processor: DocumentProcessor,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    reported: list[BaseException] = []
    monkeypatch.setattr("askit_api.documents.processing.report_unexpected", reported.append)
    unreadable = await store_document(db_engine, storage, b"%PDF-1.4 broken")
    await processor.process(unreadable.business_id, unreadable.document_id)
    passing = await store_document(db_engine, storage)
    embeddings.error = EmbeddingError("status 503")

    await processor.process(passing.business_id, passing.document_id)

    # An unreadable file is the owner's to fix, with its reason on the
    # document; an outage or a bug is ours (rules, 15).
    assert [type(error) for error in reported] == [EmbeddingError]


async def test_a_document_replaced_while_processing_keeps_the_new_version(
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    embeddings: FakeEmbeddings,
    processor: DocumentProcessor,
) -> None:
    stored = await store_document(db_engine, storage)

    async def replace_it() -> None:
        # What PUT /documents/{id}/file leaves behind (sub-phase 4c).
        await run_sql(
            db_engine,
            "UPDATE documents SET status = 'pending', processing_started_at = NULL,"
            " processing_attempts = 0 WHERE id = :id",
            stored.document_id,
        )

    embeddings.during_call = replace_it

    await processor.process(stored.business_id, stored.document_id)

    document = await load_document(db_engine, stored.document_id)
    assert document is not None
    assert (document.status, document.chunk_count) == ("pending", 0)
    assert await load_chunks(db_engine, stored.document_id) == []


async def test_a_document_deleted_while_processing_leaves_nothing_behind(
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    embeddings: FakeEmbeddings,
    processor: DocumentProcessor,
) -> None:
    stored = await store_document(db_engine, storage)

    async def delete_it() -> None:
        await run_sql(db_engine, "DELETE FROM documents WHERE id = :id", stored.document_id)

    embeddings.during_call = delete_it

    await processor.process(stored.business_id, stored.document_id)

    assert await load_document(db_engine, stored.document_id) is None
    assert await load_chunks(db_engine, stored.document_id) == []


async def test_never_processes_a_document_of_another_business(
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    embeddings: FakeEmbeddings,
    processor: DocumentProcessor,
) -> None:
    own = await store_document(db_engine, storage, owner="user_owner_a")
    intruder = await store_document(db_engine, storage, owner="user_owner_b")

    await processor.process(intruder.business_id, own.document_id)

    document = await load_document(db_engine, own.document_id)
    assert document is not None
    assert (document.status, document.processing_attempts) == ("pending", 0)
    assert embeddings.calls == []
