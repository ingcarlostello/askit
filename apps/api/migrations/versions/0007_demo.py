"""Demo businesses, the demo channel and the demo's daily count per account.

Revision ID: 0007
Revises: 0006
Create Date: 2026-11-11

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0007"
down_revision: str | Sequence[str] | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # A business marked as a demo answers anyone signed in (plan, Phase 7).
    # Only the owner role marks one (scripts/set_demo_business.py): askit_app
    # can't update businesses.
    op.add_column("businesses", sa.Column("demo_slug", sa.String(length=40), nullable=True))
    op.create_unique_constraint(op.f("uq_businesses_demo_slug"), "businesses", ["demo_slug"])
    op.create_check_constraint(
        op.f("ck_businesses_demo_slug_format"),
        "businesses",
        "demo_slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'",
    )

    # The demo's questions are a channel of their own.
    op.drop_constraint(op.f("ck_conversations_channel"), "conversations", type_="check")
    op.create_check_constraint(
        op.f("ck_conversations_channel"), "conversations", "channel IN ('test', 'demo')"
    )

    # How many questions each account asked the demo, per day in UTC. It has
    # no business_id, so no Row-Level Security: only the demo service reaches
    # it (rules, 16).
    op.create_table(
        "demo_question_counts",
        sa.Column("user_id", sa.String(length=255), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("questions", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "questions >= 0", name=op.f("ck_demo_question_counts_questions_not_negative")
        ),
        sa.PrimaryKeyConstraint("user_id", "day", name=op.f("pk_demo_question_counts")),
    )
    # A question reserves its place (INSERT or UPDATE) and gives it back if it
    # fails on Askit's side (UPDATE). Never DELETE or TRUNCATE.
    op.execute("GRANT SELECT, INSERT, UPDATE ON demo_question_counts TO askit_app")


def downgrade() -> None:
    op.drop_table("demo_question_counts")

    # The old rule only allows test chats; the demo's go, with their messages.
    op.execute("DELETE FROM conversations WHERE channel = 'demo'")
    op.drop_constraint(op.f("ck_conversations_channel"), "conversations", type_="check")
    op.create_check_constraint(
        op.f("ck_conversations_channel"), "conversations", "channel IN ('test')"
    )

    op.drop_constraint(op.f("ck_businesses_demo_slug_format"), "businesses", type_="check")
    op.drop_constraint(op.f("uq_businesses_demo_slug"), "businesses", type_="unique")
    op.drop_column("businesses", "demo_slug")
