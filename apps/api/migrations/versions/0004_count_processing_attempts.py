"""Count processing attempts, and keep a start time exactly while processing.

Revision ID: 0004
Revises: 0003
Create Date: 2026-11-04

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0004"
down_revision: str | Sequence[str] | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Runs of the current version: when the last allowed one fails, the
    # document ends in error instead of being retried forever (ADR 0003).
    op.add_column(
        "documents",
        sa.Column("processing_attempts", sa.Integer(), server_default=sa.text("0"), nullable=False),
    )
    op.create_check_constraint(
        op.f("ck_documents_processing_attempts_not_negative"),
        "documents",
        "processing_attempts >= 0",
    )
    # The start time tells one run from the next (ADR 0003), so it exists
    # exactly while the document is processing.
    op.create_check_constraint(
        op.f("ck_documents_started_at_with_processing"),
        "documents",
        "(status = 'processing') = (processing_started_at IS NOT NULL)",
    )


def downgrade() -> None:
    op.drop_constraint(op.f("ck_documents_started_at_with_processing"), "documents", type_="check")
    op.drop_constraint(
        op.f("ck_documents_processing_attempts_not_negative"), "documents", type_="check"
    )
    op.drop_column("documents", "processing_attempts")
