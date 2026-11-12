"""The background task that turns a pending document into chunks with
embeddings (rules, 5). It takes only ids and reloads everything, so running it
twice is harmless and it could move to a separate worker unchanged. How a run
claims a document, retries and recovers: ADR 0003."""

import asyncio
import logging
import time
import traceback
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from askit_api.core.db import bind_business
from askit_api.core.monitoring import report_unexpected
from askit_api.documents import repository
from askit_api.documents.constants import MAX_PROCESSING_ATTEMPTS, PROCESSING_FAILED
from askit_api.documents.helpers import storage_key
from askit_api.documents.repository import ClaimedDocument, NewChunk
from askit_api.documents.schemas import DocumentStatus
from askit_api.embeddings.base import EmbeddingProvider
from askit_api.ingestion.chunking import TextChunk, chunk_blocks
from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.exceptions import IngestionError, UnsupportedFormatError
from askit_api.ingestion.extractors import extract_blocks
from askit_api.ingestion.helpers import is_document_format
from askit_api.storage.base import FileStorage

logger = logging.getLogger(__name__)


class DocumentProcessor:
    def __init__(
        self,
        sessions: async_sessionmaker[AsyncSession],
        storage: FileStorage,
        embeddings: EmbeddingProvider,
    ) -> None:
        self._sessions = sessions
        self._storage = storage
        self._embeddings = embeddings

    async def process(self, business_id: UUID, document_id: UUID) -> None:
        """pending → processing → ready, error, or pending again after a
        passing failure. Does nothing unless the document is pending."""
        started = time.perf_counter()
        claim = await self._claim(business_id, document_id)
        if claim is None:
            return
        try:
            chunks = await self._build_chunks(claim)
        except IngestionError as error:
            # The file itself is the problem: another attempt would fail the same way.
            await self._end(claim, "error", error_code=error.code)
            return
        except Exception as error:
            # An outage or a bug: caught here, so nothing above reports it (rules, 15).
            _log_failure(claim, error)
            report_unexpected(error)
            await self._end_after_failure(claim)
            return
        await self._save(claim, chunks, started)

    async def reindex(self, business_id: UUID) -> int:
        """Builds the business's ready documents again from their originals, one
        at a time, and returns how many it took."""
        async with self._sessions() as session:
            await bind_business(session, business_id)
            document_ids = await repository.queue_ready_documents(session, business_id)
            await session.commit()
        for document_id in document_ids:
            await self.process(business_id, document_id)
        return len(document_ids)

    async def _claim(self, business_id: UUID, document_id: UUID) -> ClaimedDocument | None:
        async with self._sessions() as session:
            await bind_business(session, business_id)
            claim = await repository.claim_document(session, business_id, document_id)
            await session.commit()
        return claim

    async def _build_chunks(self, claim: ClaimedDocument) -> list[NewChunk]:
        document_format = claim.format
        if not is_document_format(document_format):
            raise UnsupportedFormatError()
        data = await self._storage.get(storage_key(claim.business_id, claim.document_id))
        # Parsing and chunking are CPU-bound: off the event loop (rules, 5).
        pieces = await asyncio.to_thread(_split, document_format, data)
        vectors = await self._embeddings.embed_documents([piece.content for piece in pieces])
        return [
            NewChunk(
                position=piece.position,
                content=piece.content,
                location=piece.location.model_dump(mode="json"),
                embedding=vector,
            )
            for piece, vector in zip(pieces, vectors, strict=True)
        ]

    async def _save(self, claim: ClaimedDocument, chunks: list[NewChunk], started: float) -> None:
        async with self._sessions() as session:
            await bind_business(session, claim.business_id)
            # Marking it ready first locks the row and checks the claim, so a
            # document replaced or deleted meanwhile gets nothing written.
            if not await repository.end_claim(session, claim, "ready", chunk_count=len(chunks)):
                logger.info("document_run_discarded document_id=%s", claim.document_id)
                return
            await repository.replace_chunks(
                session, claim, chunks, embedding_model=self._embeddings.model
            )
            await session.commit()
        logger.info(
            "document_ready document_id=%s chunks=%s attempt=%s duration_ms=%s",
            claim.document_id,
            len(chunks),
            claim.attempt,
            round((time.perf_counter() - started) * 1000),
        )

    async def _end_after_failure(self, claim: ClaimedDocument) -> None:
        """Back to the queue while attempts remain: it runs again once the owner
        lists their documents after a short wait (ADR 0003)."""
        if claim.attempt < MAX_PROCESSING_ATTEMPTS:
            await self._end(claim, "pending")
        else:
            await self._end(claim, "error", error_code=PROCESSING_FAILED)

    async def _end(
        self, claim: ClaimedDocument, status: DocumentStatus, *, error_code: str | None = None
    ) -> None:
        async with self._sessions() as session:
            await bind_business(session, claim.business_id)
            is_ended = await repository.end_claim(session, claim, status, error_code=error_code)
            await session.commit()
        if is_ended:
            logger.info(
                "document_run_ended document_id=%s status=%s error_code=%s attempt=%s",
                claim.document_id,
                status,
                error_code,
                claim.attempt,
            )


def _split(document_format: DocumentFormat, data: bytes) -> list[TextChunk]:
    return chunk_blocks(extract_blocks(document_format, data))


def _log_failure(claim: ClaimedDocument, error: Exception) -> None:
    # The type and the stack frames, never the message: it can carry document
    # text (rules, 16).
    logger.error(
        "document_run_failed document_id=%s attempt=%s type=%s\n%s",
        claim.document_id,
        claim.attempt,
        type(error).__name__,
        "".join(traceback.format_tb(error.__traceback__)),
    )
