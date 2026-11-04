"""Create documents and chunks, with pgvector and Row-Level Security.

Revision ID: 0003
Revises: 0002
Create Date: 2026-11-04

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import VECTOR
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0003"
down_revision: str | Sequence[str] | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # In public, where askit_app already has USAGE (migration 0001).
    op.execute("CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public")

    op.create_table(
        "documents",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("business_id", sa.Uuid(), nullable=False),
        sa.Column("file_name", sa.String(length=255), nullable=False),
        sa.Column("format", sa.String(length=10), nullable=False),
        sa.Column("source", sa.String(length=10), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column(
            "status", sa.String(length=20), server_default=sa.text("'pending'"), nullable=False
        ),
        sa.Column("error_code", sa.String(length=50), nullable=True),
        sa.Column("chunk_count", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("processing_started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "format IN ('pdf', 'docx', 'pptx', 'xlsx', 'csv', 'md', 'txt')",
            name=op.f("ck_documents_format"),
        ),
        sa.CheckConstraint("source IN ('upload', 'paste')", name=op.f("ck_documents_source")),
        sa.CheckConstraint(
            "status IN ('pending', 'processing', 'ready', 'error')",
            name=op.f("ck_documents_status"),
        ),
        sa.CheckConstraint(
            "(status = 'error') = (error_code IS NOT NULL)",
            name=op.f("ck_documents_error_code_with_error"),
        ),
        sa.CheckConstraint("size_bytes >= 0", name=op.f("ck_documents_size_bytes_not_negative")),
        sa.CheckConstraint("chunk_count >= 0", name=op.f("ck_documents_chunk_count_not_negative")),
        sa.ForeignKeyConstraint(
            ["business_id"],
            ["businesses.id"],
            name=op.f("fk_documents_business_id_businesses"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_documents")),
        sa.UniqueConstraint("business_id", "id", name=op.f("uq_documents_business_id_id")),
    )

    op.create_table(
        "chunks",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("business_id", sa.Uuid(), nullable=False),
        sa.Column("document_id", sa.Uuid(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("source_name", sa.String(length=255), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("location", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        # voyage-4's default size; changing it means re-embedding every chunk.
        sa.Column("embedding", VECTOR(1024), nullable=False),
        sa.Column("embedding_model", sa.String(length=50), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("position >= 0", name=op.f("ck_chunks_position_not_negative")),
        # Foreign key checks bypass Row-Level Security: the composite key keeps
        # each chunk on a document of its own business.
        sa.ForeignKeyConstraint(
            ["business_id", "document_id"],
            ["documents.business_id", "documents.id"],
            name=op.f("fk_chunks_business_id_document_id_documents"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_chunks")),
        sa.UniqueConstraint(
            "business_id",
            "document_id",
            "position",
            name=op.f("uq_chunks_business_id_document_id_position"),
        ),
    )

    # Row-Level Security, the second isolation barrier (rules, 16): askit_app
    # only sees and writes the rows of the business bound to the transaction
    # (core.db.bind_business); with none bound, nothing matches. NULLIF because
    # once a connection has used the setting, later transactions read '' in
    # place of NULL. No FORCE: the owner runs migrations and test cleanup.
    op.execute("ALTER TABLE documents ENABLE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY business_isolation ON documents TO askit_app
        USING (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        WITH CHECK (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        """
    )
    op.execute("ALTER TABLE chunks ENABLE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY business_isolation ON chunks TO askit_app
        USING (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        WITH CHECK (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        """
    )

    # Least privilege: chunks are replaced, never edited. Never TRUNCATE, which
    # ignores Row-Level Security.
    op.execute("GRANT SELECT, INSERT, UPDATE, DELETE ON documents TO askit_app")
    op.execute("GRANT SELECT, INSERT, DELETE ON chunks TO askit_app")


def downgrade() -> None:
    # Policies, Row-Level Security and grants go with the tables.
    op.drop_table("chunks")
    op.drop_table("documents")
    # Without CASCADE: it fails safely if anything else uses the extension.
    op.execute("DROP EXTENSION IF EXISTS vector")
