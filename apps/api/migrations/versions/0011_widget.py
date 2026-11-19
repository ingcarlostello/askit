"""The widget: the business's public key, Row-Level Security on businesses so an
owner sets their link's address once from the dashboard, the widget's
settings, its logo and the widget channel.

Revision ID: 0011
Revises: 0010
Create Date: 2026-11-19

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0011"
down_revision: str | Sequence[str] | None = "0010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # The widget's snippet names its business by this key (plan, 8.3): "pk_"
    # and 20 hexadecimal characters from Postgres's strong random source. It
    # never changes, so the snippet an owner pasted keeps working; askit_app
    # can't update it (the grant below covers the address only).
    op.add_column(
        "businesses",
        sa.Column(
            "public_key",
            sa.String(length=23),
            server_default=sa.text(
                "'pk_' || substr(replace(gen_random_uuid()::text, '-', ''), 1, 20)"
            ),
            nullable=True,
        ),
    )
    op.execute(
        "UPDATE businesses"
        " SET public_key = 'pk_' || substr(replace(gen_random_uuid()::text, '-', ''), 1, 20)"
    )
    op.alter_column("businesses", "public_key", nullable=False)
    op.create_unique_constraint(op.f("uq_businesses_public_key"), "businesses", ["public_key"])
    op.create_check_constraint(
        op.f("ck_businesses_public_key_format"), "businesses", "public_key ~ '^pk_[0-9a-f]{20}$'"
    )

    # Row-Level Security on businesses, which had none (only its service reaches
    # it, rules 16). Finding and creating a business stay open: the dashboard
    # finds it by its owner, the demo by its slug and the link by its address,
    # all before binding one. Updating is new: an owner sets their link's
    # address from the dashboard (8.3), on the bound business only and only
    # while it has none, so it's set once; support changes it as the owner role
    # (scripts/set_public_link.py). Nothing else of a business can change.
    op.execute("ALTER TABLE businesses ENABLE ROW LEVEL SECURITY")
    op.execute("CREATE POLICY find_any ON businesses FOR SELECT TO askit_app USING (true)")
    op.execute("CREATE POLICY create_own ON businesses FOR INSERT TO askit_app WITH CHECK (true)")
    op.execute(
        """
        CREATE POLICY set_address_once ON businesses FOR UPDATE TO askit_app
        USING (
            id = NULLIF(current_setting('app.business_id', true), '')::uuid
            AND public_slug IS NULL
        )
        WITH CHECK (id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        """
    )
    op.execute("GRANT UPDATE (public_slug) ON businesses TO askit_app")

    # The widget's settings, beside the link's (design 2f): on until turned off,
    # though without allowed sites it shows nowhere; Askit's lime; the right
    # corner; and the sites, as origins, at most 20.
    op.add_column(
        "channel_settings",
        sa.Column("widget_enabled", sa.Boolean(), server_default=sa.true(), nullable=False),
    )
    op.add_column(
        "channel_settings",
        sa.Column("widget_color", sa.String(length=7), server_default="#c7f33c", nullable=False),
    )
    op.add_column(
        "channel_settings",
        sa.Column("widget_position", sa.String(length=5), server_default="right", nullable=False),
    )
    op.add_column(
        "channel_settings",
        sa.Column(
            "allowed_origins",
            postgresql.ARRAY(sa.String(length=270)),
            server_default=sa.text("'{}'::varchar[]"),
            nullable=False,
        ),
    )
    op.create_check_constraint(
        op.f("ck_channel_settings_widget_color_format"),
        "channel_settings",
        "widget_color ~ '^#[0-9a-f]{6}$'",
    )
    op.create_check_constraint(
        op.f("ck_channel_settings_widget_position_known"),
        "channel_settings",
        "widget_position IN ('left', 'right')",
    )
    op.create_check_constraint(
        op.f("ck_channel_settings_allowed_origins_at_most_twenty"),
        "channel_settings",
        "cardinality(allowed_origins) <= 20",
    )
    # The owner now writes the link's switch and the widget's settings from the
    # dashboard, still only on the bound business (migration 0010's policy).
    op.execute("GRANT INSERT, UPDATE ON channel_settings TO askit_app")

    # The widget's logo (8.3c), one per business, in Postgres and outside the
    # 10 MB: PNG, JPEG or WebP up to 256 KB. Its digest, a SHA-256 of the image,
    # versions its public address, so caches keep it until it changes.
    op.create_table(
        "widget_logos",
        sa.Column("business_id", sa.Uuid(), nullable=False),
        sa.Column("content_type", sa.String(length=20), nullable=False),
        sa.Column("image", sa.LargeBinary(), nullable=False),
        sa.Column("digest", sa.String(length=64), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "content_type IN ('image/png', 'image/jpeg', 'image/webp')",
            name=op.f("ck_widget_logos_content_type_known"),
        ),
        sa.CheckConstraint(
            "octet_length(image) <= 262144", name=op.f("ck_widget_logos_image_at_most_256_kb")
        ),
        sa.CheckConstraint("digest ~ '^[0-9a-f]{64}$'", name=op.f("ck_widget_logos_digest_format")),
        sa.ForeignKeyConstraint(
            ["business_id"],
            ["businesses.id"],
            name=op.f("fk_widget_logos_business_id_businesses"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("business_id", name=op.f("pk_widget_logos")),
    )
    op.execute("ALTER TABLE widget_logos ENABLE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY business_isolation ON widget_logos TO askit_app
        USING (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        WITH CHECK (business_id = NULLIF(current_setting('app.business_id', true), '')::uuid)
        """
    )
    # An owner replaces or removes their logo; DELETE respects Row-Level
    # Security, TRUNCATE wouldn't and isn't granted.
    op.execute("GRANT SELECT, INSERT, UPDATE, DELETE ON widget_logos TO askit_app")

    # The widget's chats are a channel of their own.
    op.drop_constraint(op.f("ck_conversations_channel"), "conversations", type_="check")
    op.create_check_constraint(
        op.f("ck_conversations_channel"),
        "conversations",
        "channel IN ('test', 'demo', 'link', 'widget')",
    )


def downgrade() -> None:
    # The old rule has no widget channel: the widget's chats go, with their
    # messages.
    op.execute("DELETE FROM conversations WHERE channel = 'widget'")
    op.drop_constraint(op.f("ck_conversations_channel"), "conversations", type_="check")
    op.create_check_constraint(
        op.f("ck_conversations_channel"), "conversations", "channel IN ('test', 'demo', 'link')"
    )

    # The policy, Row-Level Security and the grants go with the table.
    op.drop_table("widget_logos")

    op.execute("REVOKE INSERT, UPDATE ON channel_settings FROM askit_app")
    # The checks go with their columns.
    op.drop_column("channel_settings", "allowed_origins")
    op.drop_column("channel_settings", "widget_position")
    op.drop_column("channel_settings", "widget_color")
    op.drop_column("channel_settings", "widget_enabled")

    op.execute("REVOKE UPDATE (public_slug) ON businesses FROM askit_app")
    op.execute("DROP POLICY set_address_once ON businesses")
    op.execute("DROP POLICY create_own ON businesses")
    op.execute("DROP POLICY find_any ON businesses")
    op.execute("ALTER TABLE businesses DISABLE ROW LEVEL SECURITY")

    op.drop_constraint(op.f("ck_businesses_public_key_format"), "businesses", type_="check")
    op.drop_constraint(op.f("uq_businesses_public_key"), "businesses", type_="unique")
    op.drop_column("businesses", "public_key")
