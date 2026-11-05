"""Create the businesses table.

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-04

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0002"
down_revision: str | Sequence[str] | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # One business per Clerk account (plan, Phase 4). No business_id column and
    # so no RLS policy: only the businesses service reaches it (rules, 16).
    op.create_table(
        "businesses",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("owner_user_id", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_businesses")),
        sa.UniqueConstraint("owner_user_id", name=op.f("uq_businesses_owner_user_id")),
    )
    # Only what the API does: find the owner's business and create it
    # (INSERT ... RETURNING needs SELECT too).
    op.execute("GRANT SELECT, INSERT ON businesses TO askit_app")


def downgrade() -> None:
    # The grant goes with the table.
    op.drop_table("businesses")
