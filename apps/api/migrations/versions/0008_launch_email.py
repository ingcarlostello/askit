"""When each waitlist entry got the launch email.

Revision ID: 0008
Revises: 0007
Create Date: 2026-11-12

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0008"
down_revision: str | Sequence[str] | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # The launch email goes once per person (plan, 7k): sending it marks the
    # entry, so a new run of scripts/send_launch_email.py skips it. That script
    # runs as the owner role, so askit_app gets no new grant.
    op.add_column(
        "waitlist_entries",
        sa.Column("launch_email_sent_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("waitlist_entries", "launch_email_sent_at")
