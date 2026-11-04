from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses.dependencies import get_current_business
from askit_api.businesses.models import Business
from askit_api.core.config import Settings, get_settings
from askit_api.core.db import get_session
from askit_api.core.errors import ErrorResponse
from askit_api.documents.constants import BYTES_PER_MB
from askit_api.documents.schemas import DocumentListOut, DocumentOut, PasteTextRequest
from askit_api.documents.service import DocumentsService, IncomingFile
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


def get_documents_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    storage: Annotated[FileStorage, Depends(get_file_storage)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> DocumentsService:
    return DocumentsService(session, storage, settings.max_storage_mb * BYTES_PER_MB)


# Plain aliases (not `type` statements): FastAPI reads the Annotated metadata.
CurrentBusiness = Annotated[Business, Depends(get_current_business)]
Service = Annotated[DocumentsService, Depends(get_documents_service)]


@router.get("", responses=_UNAUTHORIZED)
async def list_documents(business: CurrentBusiness, service: Service) -> DocumentListOut:
    """The business's documents, newest first, and how much storage they use."""
    result = await service.list(business.id)
    return DocumentListOut(
        documents=[DocumentOut.model_validate(document) for document in result.documents],
        storage_used_bytes=result.storage_used_bytes,
        storage_limit_bytes=result.storage_limit_bytes,
    )


@router.post("", status_code=status.HTTP_201_CREATED, responses=_UNAUTHORIZED | _REJECTED)
async def upload_document(
    file: UploadFile, business: CurrentBusiness, service: Service
) -> DocumentOut:
    """One file per request, so the browser can show each one's progress.
    The document is created pending; processing comes after (sub-phase 4d)."""
    incoming = IncomingFile(file_name=file.filename, data=await file.read())
    return DocumentOut.model_validate(await service.upload(business.id, incoming))


@router.post("/text", status_code=status.HTTP_201_CREATED, responses=_UNAUTHORIZED | _REJECTED)
async def paste_text(
    body: PasteTextRequest, business: CurrentBusiness, service: Service
) -> DocumentOut:
    """A pasted text, usually an FAQ, saved as a Markdown document."""
    return DocumentOut.model_validate(await service.paste(business.id, body.title, body.text))


@router.put("/{document_id}/file", responses=_UNAUTHORIZED | _NOT_FOUND | _REJECTED)
async def replace_document(
    document_id: UUID, file: UploadFile, business: CurrentBusiness, service: Service
) -> DocumentOut:
    """A new version of the document; it goes back to pending."""
    incoming = IncomingFile(file_name=file.filename, data=await file.read())
    return DocumentOut.model_validate(await service.replace(business.id, document_id, incoming))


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
