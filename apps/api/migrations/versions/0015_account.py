"""Account (plan, 8.7): the account's own settings, and what askit_app needs to
delete an account from Account.

Three columns on accounts: the time zone (NULL: automatic, the browser's), the
theme and the card shadow. askit_app already reads and updates accounts (0012).

Deleting from Account runs 8.4's deletion core as askit_app (8.7e1), so the
owner role is no longer the only one that deletes:
- businesses gains a DELETE policy: only the bound business, and never a demo
  business, which only loses its mark as the owner role. Every table with its
  business_id follows by its foreign key's cascade, which Postgres runs as the
  tables' owner;
- askit_app deletes from accounts, subscriptions and demo_question_counts,
  which have no business_id (their barrier is the grants, rules 16);
- it writes the tombstone and the retired address. Both are upserts (a rerun
  writes them again), so it also updates their one timestamp. It never deletes
  them: the owner role's purge does.

Revision ID: 0015
Revises: 0014
Create Date: 2026-11-28

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0015"
down_revision: str | Sequence[str] | None = "0014"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("accounts", sa.Column("time_zone", sa.String(length=64), nullable=True))
    op.add_column(
        "accounts",
        sa.Column("theme", sa.String(length=10), server_default="light", nullable=False),
    )
    op.add_column(
        "accounts",
        sa.Column("card_shadow", sa.String(length=10), server_default="none", nullable=False),
    )
    op.create_check_constraint(
        op.f("ck_accounts_theme"), "accounts", "theme IN ('light', 'dark', 'system')"
    )
    op.create_check_constraint(
        op.f("ck_accounts_card_shadow"),
        "accounts",
        "card_shadow IN ('none', 'typical', 'optimized')",
    )

    op.execute(
        """
        CREATE POLICY delete_bound ON businesses FOR DELETE TO askit_app
        USING (
            id = NULLIF(current_setting('app.business_id', true), '')::uuid
            AND demo_slug IS NULL
        )
        """
    )
    op.execute("GRANT DELETE ON businesses TO askit_app")
    op.execute("GRANT DELETE ON accounts, subscriptions, demo_question_counts TO askit_app")
    op.execute("GRANT INSERT, UPDATE (deleted_at) ON deleted_accounts TO askit_app")
    op.execute("GRANT INSERT, UPDATE (retired_at) ON retired_public_slugs TO askit_app")


def downgrade() -> None:
    op.execute("REVOKE INSERT, UPDATE (retired_at) ON retired_public_slugs FROM askit_app")
    op.execute("REVOKE INSERT, UPDATE (deleted_at) ON deleted_accounts FROM askit_app")
    op.execute("REVOKE DELETE ON accounts, subscriptions, demo_question_counts FROM askit_app")
    op.execute("REVOKE DELETE ON businesses FROM askit_app")
    op.execute("DROP POLICY delete_bound ON businesses")

    op.drop_constraint(op.f("ck_accounts_card_shadow"), "accounts", type_="check")
    op.drop_constraint(op.f("ck_accounts_theme"), "accounts", type_="check")
    op.drop_column("accounts", "card_shadow")
    op.drop_column("accounts", "theme")
    op.drop_column("accounts", "time_zone")
