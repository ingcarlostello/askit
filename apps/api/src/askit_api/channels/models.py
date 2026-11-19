from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    false,
    func,
    text,
    true,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from askit_api.channels.constants import (
    DEFAULT_WIDGET_COLOR,
    DEFAULT_WIDGET_POSITION,
    MAX_ALLOWED_ORIGINS,
    ORIGIN_MAX_LENGTH,
    WIDGET_COLOR_PATTERN,
)
from askit_api.core.db import Base


class ChannelSettings(Base):
    """A business's customer channels (plan, Phase 8): its public link and its
    widget. One row per business, from the first time its settings are saved.

    Row-Level Security: the app role only reads and writes the row of the
    business bound to the transaction (core.db.bind_business), from the
    dashboard's Widget & link section (8.3). The owner role writes it too
    (scripts/set_public_link.py).
    """

    __tablename__ = "channel_settings"
    __table_args__ = (
        CheckConstraint(f"widget_color ~ '{WIDGET_COLOR_PATTERN}'", name="widget_color_format"),
        CheckConstraint("widget_position IN ('left', 'right')", name="widget_position_known"),
        CheckConstraint(
            f"cardinality(allowed_origins) <= {MAX_ALLOWED_ORIGINS}",
            name="allowed_origins_at_most_twenty",
        ),
    )

    business_id: Mapped[UUID] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"), primary_key=True
    )
    # Off until the owner turns the link on.
    link_enabled: Mapped[bool] = mapped_column(Boolean, server_default=false())
    # On until turned off, though without allowed sites it shows nowhere.
    widget_enabled: Mapped[bool] = mapped_column(Boolean, server_default=true())
    # #rrggbb, on the bubble and the send button (design 2f).
    widget_color: Mapped[str] = mapped_column(String(7), server_default=DEFAULT_WIDGET_COLOR)
    # The bottom corner the bubble sits in: channels.constants.WidgetPosition.
    widget_position: Mapped[str] = mapped_column(String(5), server_default=DEFAULT_WIDGET_POSITION)
    # Where the widget may show, as https origins (widget.helpers.allowed_origin).
    allowed_origins: Mapped[list[str]] = mapped_column(
        ARRAY(String(ORIGIN_MAX_LENGTH)), server_default=text("'{}'::varchar[]")
    )
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
