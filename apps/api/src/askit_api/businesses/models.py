from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from askit_api.businesses.constants import OWNER_USER_ID_MAX_LENGTH
from askit_api.core.db import Base


class Business(Base):
    """The owner's business: one per Clerk account in the MVP (plan, Phase 4).

    Its id is the business_id of everything it owns. It has no business_id
    column of its own, so it has no RLS policy: only the businesses service
    reaches this table (rules, 16).
    """

    __tablename__ = "businesses"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    # The Clerk user id (`sub` of the session token).
    owner_user_id: Mapped[str] = mapped_column(String(OWNER_USER_ID_MAX_LENGTH), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
