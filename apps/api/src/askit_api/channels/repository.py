"""A business's customer channels. Every function takes the business explicitly
and filters by it in SQL, on top of Row-Level Security (rules, 16)."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.channels.models import ChannelSettings


async def is_link_enabled(session: AsyncSession, business_id: UUID) -> bool:
    """Off without a row: a link starts off (migration 0010)."""
    statement = select(ChannelSettings.link_enabled).where(
        ChannelSettings.business_id == business_id
    )
    return (await session.scalar(statement)) is True
