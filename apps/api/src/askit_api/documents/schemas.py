from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints

from askit_api.documents.constants import PASTE_TEXT_MAX_CHARS, PASTE_TITLE_MAX_LENGTH
from askit_api.ingestion.constants import DocumentFormat

type DocumentStatus = Literal["pending", "processing", "ready", "error"]
type DocumentSource = Literal["upload", "paste"]
# Why a document ended in error: the file itself (ingestion.exceptions), or
# processing failed on every attempt (PROCESSING_FAILED, documents.constants).
type DocumentErrorCode = Literal[
    "UNSUPPORTED_FORMAT",
    "CONTENT_MISMATCH",
    "FILE_UNREADABLE",
    "NO_EXTRACTABLE_TEXT",
    "PROCESSING_FAILED",
]


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    file_name: str
    format: DocumentFormat
    source: DocumentSource
    size_bytes: int
    status: DocumentStatus
    # A stable code the web translates (rules, 15); only when status is "error".
    error_code: DocumentErrorCode | None
    chunk_count: int
    created_at: datetime
    updated_at: datetime


class DocumentListOut(BaseModel):
    documents: list[DocumentOut]
    storage_used_bytes: int
    storage_limit_bytes: int


class PasteTextRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=PASTE_TITLE_MAX_LENGTH,
            pattern=r"^[^\x00-\x1f\x7f]+$",
        ),
    ]
    text: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=PASTE_TEXT_MAX_CHARS)
    ]
