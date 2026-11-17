from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, DateTime, ForeignKey, false, func
from sqlalchemy.orm import Mapped, mapped_column

from askit_api.core.db import Base


class ChannelSettings(Base):
    """A business's customer channels (plan, Phase 8): the public link now, the
    widget from 8.3. One row per business, from the first time the owner role
    turns its link on or off.

    Row-Level Security: the app role only reads the row of the business bound
    to the transaction (core.db.bind_business), and can't write it: only the
    owner role does (scripts/set_public_link.py).
    """

    __tablename__ = "channel_settings"

    business_id: Mapped[UUID] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"), primary_key=True
    )
    # Off until the owner role turns the link on.
    link_enabled: Mapped[bool] = mapped_column(Boolean, server_default=false())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
