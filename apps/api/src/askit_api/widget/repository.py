"""The widget's logo. Every function takes the business explicitly and filters
by it in SQL, on top of Row-Level Security (rules, 16)."""

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.widget.models import WidgetLogo


async def find_logo(session: AsyncSession, business_id: UUID) -> WidgetLogo | None:
    statement = select(WidgetLogo).where(WidgetLogo.business_id == business_id)
    return (await session.scalars(statement)).one_or_none()


async def find_logo_version(session: AsyncSession, business_id: UUID) -> str | None:
    """The logo's digest without its image; None without a logo."""
    statement = select(WidgetLogo.digest).where(WidgetLogo.business_id == business_id)
    return await session.scalar(statement)


async def save_logo(
    session: AsyncSession, business_id: UUID, *, content_type: str, image: bytes, digest: str
) -> None:
    """Creates the business's logo or replaces it."""
    values = {"content_type": content_type, "image": image, "digest": digest}
    statement = (
        insert(WidgetLogo)
        .values(business_id=business_id, **values)
        .on_conflict_do_update(
            index_elements=[WidgetLogo.business_id],
            set_={**values, "updated_at": func.now()},
            where=WidgetLogo.business_id == business_id,
        )
    )
    await session.execute(statement)


async def delete_logo(session: AsyncSession, business_id: UUID) -> None:
    statement = delete(WidgetLogo).where(WidgetLogo.business_id == business_id)
    await session.execute(statement.execution_options(synchronize_session=False))
