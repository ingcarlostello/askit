from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses.models import Business


async def find_by_id(session: AsyncSession, business_id: UUID) -> Business | None:
    return await session.get(Business, business_id)


async def find_by_demo_slug(session: AsyncSession, demo_slug: str) -> Business | None:
    statement = select(Business).where(Business.demo_slug == demo_slug)
    return (await session.execute(statement)).scalar_one_or_none()


async def find_by_public_slug(session: AsyncSession, public_slug: str) -> Business | None:
    statement = select(Business).where(Business.public_slug == public_slug)
    return (await session.execute(statement)).scalar_one_or_none()


async def list_demo_businesses(session: AsyncSession) -> list[Business]:
    statement = select(Business).where(Business.demo_slug.is_not(None)).order_by(Business.demo_slug)
    return list((await session.execute(statement)).scalars())


async def find_by_owner(session: AsyncSession, owner_user_id: str) -> Business | None:
    statement = select(Business).where(Business.owner_user_id == owner_user_id)
    return (await session.execute(statement)).scalar_one_or_none()


async def insert_unless_owned(session: AsyncSession, owner_user_id: str) -> Business | None:
    """Creates the owner's business, or returns None if they already have one."""
    statement = (
        insert(Business)
        .values(owner_user_id=owner_user_id)
        .on_conflict_do_nothing(index_elements=[Business.owner_user_id])
        .returning(Business)
    )
    return (await session.execute(statement)).scalar_one_or_none()
