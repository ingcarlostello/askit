from datetime import datetime
from uuid import UUID

from pgvector.sqlalchemy import VECTOR
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from askit_api.core.db import Base
from askit_api.documents.constants import (
    EMBEDDING_DIMENSIONS,
    EMBEDDING_MODEL_MAX_LENGTH,
    ERROR_CODE_MAX_LENGTH,
    FILE_NAME_MAX_LENGTH,
)


class Document(Base):
    """A file the owner uploaded or a text they pasted (plan, Phase 4).

    Row-Level Security: the app role only sees and writes the rows of the
    business bound to the transaction (core.db.bind_business). The original
    lives in R2 at businesses/<business_id>/documents/<id> (rules, 16), so no
    storage key is kept here.
    """

    __tablename__ = "documents"
    __table_args__ = (
        CheckConstraint(
            "format IN ('pdf', 'docx', 'pptx', 'xlsx', 'csv', 'md', 'txt')", name="format"
        ),
        CheckConstraint("source IN ('upload', 'paste')", name="source"),
        CheckConstraint("status IN ('pending', 'processing', 'ready', 'error')", name="status"),
        CheckConstraint(
            "(status = 'error') = (error_code IS NOT NULL)", name="error_code_with_error"
        ),
        CheckConstraint("size_bytes >= 0", name="size_bytes_not_negative"),
        CheckConstraint("chunk_count >= 0", name="chunk_count_not_negative"),
        CheckConstraint("processing_attempts >= 0", name="processing_attempts_not_negative"),
        # The start time tells one processing run from the next (ADR 0003).
        CheckConstraint(
            "(status = 'processing') = (processing_started_at IS NOT NULL)",
            name="started_at_with_processing",
        ),
        # Target of the chunks' foreign key, so a chunk can only point at a
        # document of its own business.
        UniqueConstraint("business_id", "id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    business_id: Mapped[UUID] = mapped_column(ForeignKey("businesses.id", ondelete="CASCADE"))
    file_name: Mapped[str] = mapped_column(String(FILE_NAME_MAX_LENGTH))
    format: Mapped[str] = mapped_column(String(10))
    source: Mapped[str] = mapped_column(String(10))
    # Counts toward the 10 MB per account (plan, 10.3).
    size_bytes: Mapped[int]
    status: Mapped[str] = mapped_column(String(20), server_default=text("'pending'"))
    # A stable code the web translates (rules, 15); set only when status is error.
    error_code: Mapped[str | None] = mapped_column(String(ERROR_CODE_MAX_LENGTH))
    chunk_count: Mapped[int] = mapped_column(server_default=text("0"))
    # Set only while processing: it identifies the run, and shows when one
    # died, e.g. in a restart (rules, 5).
    processing_started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Runs of the current version; a replace starts again from 0.
    processing_attempts: Mapped[int] = mapped_column(server_default=text("0"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    # For a pending document, when it joined the queue.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class Chunk(Base):
    """A passage of a document with its embedding: what retrieval returns.

    It carries its own metadata (rules, 17): business, document, source name
    and location. Row-Level Security as for documents.
    """

    __tablename__ = "chunks"
    __table_args__ = (
        # Foreign key checks bypass Row-Level Security: this composite key is
        # what stops a chunk of one business from pointing at another's document.
        ForeignKeyConstraint(
            ["business_id", "document_id"],
            ["documents.business_id", "documents.id"],
            ondelete="CASCADE",
        ),
        UniqueConstraint("business_id", "document_id", "position"),
        CheckConstraint("position >= 0", name="position_not_negative"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    business_id: Mapped[UUID]
    document_id: Mapped[UUID]
    # Order of the chunk inside its document.
    position: Mapped[int]
    # The document's name when the chunk was made, shown in the citation.
    source_name: Mapped[str] = mapped_column(String(FILE_NAME_MAX_LENGTH))
    content: Mapped[str] = mapped_column(Text)
    # Where the passage is, per format (plan, 5.4): page, slide, sheet and row,
    # or section.
    location: Mapped[dict[str, str | int]] = mapped_column(JSONB)
    embedding: Mapped[list[float]] = mapped_column(VECTOR(EMBEDDING_DIMENSIONS))
    # Documents and questions must be embedded with the same model (plan, 7.1).
    embedding_model: Mapped[str] = mapped_column(String(EMBEDDING_MODEL_MAX_LENGTH))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
