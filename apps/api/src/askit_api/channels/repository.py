"""A business's customer channels. Every function takes the business explicitly
and filters by it in SQL, on top of Row-Level Security (rules, 16)."""

from typing import TypedDict
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.channels.models import ChannelSettings


class SettingsValues(TypedDict, total=False):
    """The columns to write. Those left out stay as they are, or take their
    defaults in a new row."""

    link_enabled: bool
    widget_enabled: bool
    widget_color: str
    widget_position: str
    allowed_origins: list[str]


async def is_link_enabled(session: AsyncSession, business_id: UUID) -> bool:
    """Off without a row: a link starts off (migration 0010)."""
    statement = select(ChannelSettings.link_enabled).where(
        ChannelSettings.business_id == business_id
    )
    return (await session.scalar(statement)) is True


async def find_settings(session: AsyncSession, business_id: UUID) -> ChannelSettings | None:
    """None until the owner first changes a channel."""
    statement = select(ChannelSettings).where(ChannelSettings.business_id == business_id)
    return (await session.scalars(statement)).one_or_none()


async def save_settings(
    session: AsyncSession, business_id: UUID, values: SettingsValues
) -> ChannelSettings:
    """Creates the business's row or changes what `values` holds."""
    statement = (
        insert(ChannelSettings)
        .values(business_id=business_id, **values)
        .on_conflict_do_update(
            index_elements=[ChannelSettings.business_id],
            set_={**values, "updated_at": func.now()},
            where=ChannelSettings.business_id == business_id,
        )
        .returning(ChannelSettings)
        # The row comes back as saved, even if this session had read it before.
        .execution_options(populate_existing=True)
    )
    return (await session.scalars(statement)).one()
