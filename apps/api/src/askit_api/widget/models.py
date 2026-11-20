from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, LargeBinary, String, func
from sqlalchemy.orm import Mapped, mapped_column

from askit_api.core.db import Base
from askit_api.widget.constants import LOGO_MAX_BYTES, LOGO_VERSION_LENGTH


class WidgetLogo(Base):
    """A business's logo (plan, 8.3c), shown by its widget and its link: one per
    business, kept in Postgres and outside the 10 MB (migration 0011).

    Row-Level Security: the app role only reads and writes the row of the
    business bound to the transaction (core.db.bind_business).
    """

    __tablename__ = "widget_logos"
    __table_args__ = (
        CheckConstraint(
            "content_type IN ('image/png', 'image/jpeg', 'image/webp')", name="content_type_known"
        ),
        CheckConstraint(f"octet_length(image) <= {LOGO_MAX_BYTES}", name="image_at_most_256_kb"),
        CheckConstraint("digest ~ '^[0-9a-f]{64}$'", name="digest_format"),
    )

    business_id: Mapped[UUID] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"), primary_key=True
    )
    content_type: Mapped[str] = mapped_column(String(20))
    image: Mapped[bytes] = mapped_column(LargeBinary)
    # The SHA-256 of the image: the version in the logo's address.
    digest: Mapped[str] = mapped_column(String(LOGO_VERSION_LENGTH))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
