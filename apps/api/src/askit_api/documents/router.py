from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, Request, Response, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from askit_api.businesses.dependencies import get_current_business
from askit_api.businesses.models import Business
from askit_api.core.config import Settings, get_settings
from askit_api.core.db import get_session
from askit_api.core.errors import ErrorResponse
from askit_api.documents.constants import BYTES_PER_MB
from askit_api.documents.processing import DocumentProcessor
from askit_api.documents.schemas import DocumentListOut, DocumentOut, PasteTextRequest
from askit_api.documents.service import DocumentsService, IncomingFile
from askit_api.embeddings.base import EmbeddingProvider
from askit_api.storage.base import FileStorage

router = APIRouter(prefix="/documents", tags=["documents"])

# Any: FastAPI's `responses` mapping is untyped.
_UNAUTHORIZED: dict[int | str, dict[str, Any]] = {
    401: {"model": ErrorResponse, "description": "Missing or invalid session token"}
}
_NOT_FOUND: dict[int | str, dict[str, Any]] = {
    404: {"model": ErrorResponse, "description": "No such document in this business"}
}
_REJECTED: dict[int | str, dict[str, Any]] = {
    409: {"model": ErrorResponse, "description": "Storage limit reached"},
    413: {"model": ErrorResponse, "description": "Request larger than any valid upload"},
    422: {
        "model": ErrorResponse,
        "description": (
            "UNSUPPORTED_FORMAT, CONTENT_MISMATCH, FILE_UNREADABLE, EMPTY_FILE, "
            "INVALID_FILE_NAME or VALIDATION_ERROR"
        ),
    },
}


def get_file_storage(request: Request) -> FileStorage:
    storage: FileStorage = request.app.state.file_storage
    return storage


def get_embedding_provider(request: Request) -> EmbeddingProvider:
    provider: EmbeddingProvider = request.app.state.embedding_provider
    return provider


def get_documents_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    storage: Annotated[FileStorage, Depends(get_file_storage)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> DocumentsService:
    return DocumentsService(session, storage, settings.max_storage_mb * BYTES_PER_MB)


class ProcessingQueue:
    """Processes documents after the response, with FastAPI background tasks
    (rules, 5): the only place that knows how processing is scheduled."""

    def __init__(self, tasks: BackgroundTasks, processor: DocumentProcessor) -> None:
        self._tasks = tasks
        self._processor = processor

    def add(self, business_id: UUID, document_id: UUID) -> None:
        self._tasks.add_task(self._processor.process, business_id, document_id)


def get_processing_queue(
    request: Request,
    tasks: BackgroundTasks,
    storage: Annotated[FileStorage, Depends(get_file_storage)],
    embeddings: Annotated[EmbeddingProvider, Depends(get_embedding_provider)],
) -> ProcessingQueue:
    # The processor opens its own sessions: it runs after the response, when
    # the request's session is done.
    sessions: async_sessionmaker[AsyncSession] = request.app.state.session_factory
    return ProcessingQueue(tasks, DocumentProcessor(sessions, storage, embeddings))


# Plain aliases (not `type` statements): FastAPI reads the Annotated metadata.
CurrentBusiness = Annotated[Business, Depends(get_current_business)]
Service = Annotated[DocumentsService, Depends(get_documents_service)]
Queue = Annotated[ProcessingQueue, Depends(get_processing_queue)]


@router.get("", responses=_UNAUTHORIZED)
async def list_documents(
    business: CurrentBusiness, service: Service, queue: Queue
) -> DocumentListOut:
    """The business's documents, newest first, and how much storage they use.
    Documents whose processing was lost or failed for a passing reason are
    queued again first (ADR 0003)."""
    for document_id in await service.requeue_stuck(business.id):
        queue.add(business.id, document_id)
    result = await service.list(business.id)
    return DocumentListOut(
        documents=[DocumentOut.model_validate(document) for document in result.documents],
        storage_used_bytes=result.storage_used_bytes,
        storage_limit_bytes=result.storage_limit_bytes,
    )


@router.post("", status_code=status.HTTP_201_CREATED, responses=_UNAUTHORIZED | _REJECTED)
async def upload_document(
    file: UploadFile, business: CurrentBusiness, service: Service, queue: Queue
) -> DocumentOut:
    """One file per request, so the browser can show each one's progress.
    The document is created pending and processed after the response."""
    incoming = IncomingFile(file_name=file.filename, data=await file.read())
    document = await service.upload(business.id, incoming)
    queue.add(business.id, document.id)
    return DocumentOut.model_validate(document)


@router.post("/text", status_code=status.HTTP_201_CREATED, responses=_UNAUTHORIZED | _REJECTED)
async def paste_text(
    body: PasteTextRequest, business: CurrentBusiness, service: Service, queue: Queue
) -> DocumentOut:
    """A pasted text, usually an FAQ, saved as a Markdown document."""
    document = await service.paste(business.id, body.title, body.text)
    queue.add(business.id, document.id)
    return DocumentOut.model_validate(document)


@router.put("/{document_id}/file", responses=_UNAUTHORIZED | _NOT_FOUND | _REJECTED)
async def replace_document(
    document_id: UUID, file: UploadFile, business: CurrentBusiness, service: Service, queue: Queue
) -> DocumentOut:
    """A new version of the document; it goes back to pending and is processed
    after the response."""
    incoming = IncomingFile(file_name=file.filename, data=await file.read())
    document = await service.replace(business.id, document_id, incoming)
    queue.add(business.id, document.id)
    return DocumentOut.model_validate(document)


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    responses=_UNAUTHORIZED | _NOT_FOUND,
)
async def delete_document(
    document_id: UUID, business: CurrentBusiness, service: Service
) -> Response:
    """Deletes the document, its chunks and its original."""
    await service.delete(business.id, document_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
