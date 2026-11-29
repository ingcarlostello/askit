"""Usage and the limit warnings (plan, 8.6).

An index on messages (business_id, created_at), for Usage's and Overview's
counts over a period; building it briefly blocks writes to messages. Two
markers on monthly_question_counts, empty until the 80 % and the 100 %
warnings of that period are claimed (8.6b), so each email goes at most once.
No new table, grant or policy: askit_app already reads and updates the counts.

Revision ID: 0014
Revises: 0013
Create Date: 2026-11-28

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0014"
down_revision: str | Sequence[str] | None = "0013"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_index("ix_messages_business_id_created_at", "messages", ["business_id", "created_at"])
    op.add_column(
        "monthly_question_counts",
        sa.Column("limit_80_notified_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "monthly_question_counts",
        sa.Column("limit_100_notified_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("monthly_question_counts", "limit_100_notified_at")
    op.drop_column("monthly_question_counts", "limit_80_notified_at")
    op.drop_index("ix_messages_business_id_created_at", table_name="messages")
