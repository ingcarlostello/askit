import logging
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.documents import repository
from askit_api.documents.constants import (
    CONTENT_TYPES,
    MAX_PROCESSING_ATTEMPTS,
    STUCK_IN_QUEUE_AFTER,
    STUCK_PROCESSING_AFTER,
)
from askit_api.documents.exceptions import (
    DocumentNotFoundError,
    EmptyFileError,
    InvalidFileNameError,
    StorageLimitReachedError,
)
from askit_api.documents.helpers import clean_file_name, storage_key
from askit_api.documents.models import Document
from askit_api.documents.repository import Passage
from askit_api.documents.schemas import DocumentSource
from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.detection import detect_format
from askit_api.storage.base import FileStorage

logger = logging.getLogger(__name__)

# Writes what must be committed with a new document, in its transaction.
type BeforeCommit = Callable[[Document], Awaitable[None]]


@dataclass(frozen=True)
class IncomingFile:
    """An upload as received: the name the browser sent and the bytes."""

    file_name: str | None
    data: bytes


@dataclass(frozen=True)
class DocumentList:
    documents: list[Document]
    storage_used_bytes: int
    storage_limit_bytes: int


@dataclass(frozen=True)
class StorageUse:
    used_bytes: int
    limit_bytes: int


@dataclass(frozen=True)
class _ValidFile:
    file_name: str
    document_format: DocumentFormat
    data: bytes


class DocumentsService:
    """The owner's documents. Every method gets the business from the verified
    session (businesses.dependencies), never from the client (rules, 8)."""

    def __init__(
        self, session: AsyncSession, storage: FileStorage, storage_limit_bytes: int
    ) -> None:
        self._session = session
        self._storage = storage
        self._limit = storage_limit_bytes

    # Before `list`, which hides the built-in in the class's annotations.
    async def passages(self, business_id: UUID) -> list[Passage]:
        """Every passage of the business, without its vector, for the
        account's export (plan, 8.7d)."""
        return await repository.list_passages(self._session, business_id)

    async def original(self, business_id: UUID, document_id: UUID) -> bytes:
        """A document's file as the owner uploaded it, from R2."""
        return await self._storage.get(storage_key(business_id, document_id))

    async def list(self, business_id: UUID) -> DocumentList:
        documents = await repository.list_documents(self._session, business_id)
        used = await repository.storage_used(self._session, business_id)
        # The request stays open while its background tasks run: it must not
        # keep a database connection meanwhile.
        await self._session.commit()
        return DocumentList(documents, used, self._limit)

    async def storage_use(self, business_id: UUID) -> StorageUse:
        """The space the business's originals take, as Documents counts it
        (Usage, plan 8.6)."""
        used = await repository.storage_used(self._session, business_id)
        return StorageUse(used_bytes=used, limit_bytes=self._limit)

    async def has_ready_document(self, business_id: UUID) -> bool:
        """Whether the assistant has anything to answer from (Overview's
        checklist, plan 8.6)."""
        return await repository.has_ready_document(self._session, business_id)

    async def requeue_stuck(self, business_id: UUID) -> Sequence[UUID]:
        """Queues again this business's documents whose processing was lost (a
        restart) or failed for a passing reason, and returns their ids to
        schedule. Those with no attempts left end in error (ADR 0003)."""
        failed = await repository.fail_stuck_documents(
            self._session,
            business_id,
            running_for=STUCK_PROCESSING_AFTER,
            max_attempts=MAX_PROCESSING_ATTEMPTS,
        )
        requeued = await repository.requeue_stuck_documents(
            self._session,
            business_id,
            queued_for=STUCK_IN_QUEUE_AFTER,
            running_for=STUCK_PROCESSING_AFTER,
            max_attempts=MAX_PROCESSING_ATTEMPTS,
        )
        await self._session.commit()
        if failed or requeued:
            logger.info("stuck_documents requeued=%s failed=%s", len(requeued), len(failed))
        return requeued

    async def upload(self, business_id: UUID, incoming: IncomingFile) -> Document:
        """Validates by extension and real content, checks the storage limit,
        keeps the original in R2 and leaves the document pending."""
        valid = _validate(incoming)
        return await self._create(business_id, valid, source="upload")

    async def paste(
        self,
        business_id: UUID,
        title: str,
        text: str,
        *,
        before_commit: BeforeCommit | None = None,
    ) -> Document:
        """A pasted text (usually an FAQ) becomes a Markdown document.
        `before_commit` writes what is committed with it: "Answer it" resolves
        its uncovered group (plan, 8.5b2)."""
        valid = _ValidFile(file_name=title, document_format="md", data=text.encode("utf-8"))
        return await self._create(business_id, valid, source="paste", before_commit=before_commit)

    async def replace(
        self, business_id: UUID, document_id: UUID, incoming: IncomingFile
    ) -> Document:
        """A new version of a document: same id and storage key, back to pending."""
        valid = _validate(incoming)
        # Locked first: a run saving its chunks finishes before they are
        # dropped, and a later one finds the document changed (ADR 0003).
        document = await self._get(business_id, document_id, lock=True)
        await repository.lock_storage(self._session, business_id)
        await self._check_room(business_id, len(valid.data), freed_bytes=document.size_bytes)

        # The old version's chunks must not answer questions any more.
        await repository.delete_chunks(self._session, business_id, document_id)
        document.file_name = valid.file_name
        document.format = valid.document_format
        document.source = "upload"
        document.size_bytes = len(valid.data)
        document.status = "pending"
        document.error_code = None
        document.chunk_count = 0
        document.processing_started_at = None
        document.processing_attempts = 0
        await self._session.flush()
        # Before the commit: a read after it would hold a connection while the
        # background task runs.
        await self._session.refresh(document)
        await self._store(document, valid)
        await self._session.commit()
        logger.info("document_replaced document_id=%s format=%s", document.id, document.format)
        return document

    async def delete(self, business_id: UUID, document_id: UUID) -> None:
        """Removes the document, its chunks and its original in R2 (Ley 1581)."""
        document = await self._get(business_id, document_id)
        await repository.delete_document(self._session, document)
        # If R2 fails, nothing is committed and the document stays whole.
        await self._storage.delete(storage_key(business_id, document_id))
        await self._session.commit()
        logger.info("document_deleted document_id=%s", document_id)

    async def _create(
        self,
        business_id: UUID,
        valid: _ValidFile,
        source: DocumentSource,
        before_commit: BeforeCommit | None = None,
    ) -> Document:
        await repository.lock_storage(self._session, business_id)
        await self._check_room(business_id, len(valid.data), freed_bytes=0)
        document = await repository.add_document(
            self._session,
            Document(
                business_id=business_id,
                file_name=valid.file_name,
                format=valid.document_format,
                source=source,
                size_bytes=len(valid.data),
            ),
        )
        # Taken now: a failed commit expires the document.
        key = storage_key(business_id, document.id)
        # If R2 fails, the row is never committed.
        await self._store(document, valid)
        try:
            if before_commit is not None:
                await before_commit(document)
            await self._session.commit()
        except Exception:
            # Nothing was committed, so its original mustn't stay in R2.
            await self._discard_original(key)
            raise
        logger.info(
            "document_added document_id=%s format=%s size_bytes=%s source=%s",
            document.id,
            document.format,
            document.size_bytes,
            source,
        )
        return document

    async def _get(self, business_id: UUID, document_id: UUID, *, lock: bool = False) -> Document:
        document = await repository.find_document(
            self._session, business_id, document_id, for_update=lock
        )
        if document is None:
            raise DocumentNotFoundError()
        return document

    async def _check_room(self, business_id: UUID, new_bytes: int, freed_bytes: int) -> None:
        used = await repository.storage_used(self._session, business_id) - freed_bytes
        if used + new_bytes > self._limit:
            raise StorageLimitReachedError(used_bytes=used, limit_bytes=self._limit)

    async def _store(self, document: Document, valid: _ValidFile) -> None:
        await self._storage.put(
            storage_key(document.business_id, document.id),
            valid.data,
            CONTENT_TYPES[valid.document_format],
        )

    async def _discard_original(self, key: str) -> None:
        try:
            await self._storage.delete(key)
        except Exception as error:
            # The commit's failure is the one the caller gets; this one is only
            # logged, with the key's ids, so the object can be found.
            logger.warning("document_original_left key=%s reason=%s", key, type(error).__name__)


def _validate(incoming: IncomingFile) -> _ValidFile:
    file_name = clean_file_name(incoming.file_name)
    if file_name is None:
        raise InvalidFileNameError()
    if not incoming.data:
        raise EmptyFileError()
    return _ValidFile(file_name, detect_format(file_name, incoming.data), incoming.data)
