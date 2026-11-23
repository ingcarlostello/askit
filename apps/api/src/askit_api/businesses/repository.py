from typing import Final, Literal
from uuid import UUID

from sqlalchemy import exists, or_, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses.models import Business

# Postgres's SQLSTATE for a duplicate key.
UNIQUE_VIOLATION: Final = "23505"

type PublicSlugOutcome = Literal["set", "already_set", "taken"]


async def find_by_id(session: AsyncSession, business_id: UUID) -> Business | None:
    return await session.get(Business, business_id)


async def find_by_demo_slug(session: AsyncSession, demo_slug: str) -> Business | None:
    statement = select(Business).where(Business.demo_slug == demo_slug)
    return (await session.execute(statement)).scalar_one_or_none()


async def find_by_public_slug(session: AsyncSession, public_slug: str) -> Business | None:
    statement = select(Business).where(Business.public_slug == public_slug)
    return (await session.execute(statement)).scalar_one_or_none()


async def find_by_public_key(session: AsyncSession, public_key: str) -> Business | None:
    statement = select(Business).where(Business.public_key == public_key)
    return (await session.execute(statement)).scalar_one_or_none()


async def list_demo_businesses(session: AsyncSession) -> list[Business]:
    statement = select(Business).where(Business.demo_slug.is_not(None)).order_by(Business.demo_slug)
    return list((await session.execute(statement)).scalars())


async def find_by_owner(session: AsyncSession, owner_user_id: str) -> Business | None:
    statement = select(Business).where(Business.owner_user_id == owner_user_id)
    return (await session.execute(statement)).scalar_one_or_none()


async def is_slug_used(session: AsyncSession, slug: str) -> bool:
    """Whether a business has `slug` as its demo's address or its link's."""
    used = exists().where(or_(Business.demo_slug == slug, Business.public_slug == slug))
    return await session.scalar(select(used)) is True


async def set_public_slug_once(
    session: AsyncSession, business_id: UUID, slug: str
) -> PublicSlugOutcome:
    """Gives the business its link's address, unless it already has one or
    another business took the address meanwhile. Row-Level Security allows it
    on the bound business only (migration 0011). The business loaded in this
    session gets the address too."""
    statement = (
        update(Business)
        .where(Business.id == business_id, Business.public_slug.is_(None))
        .values(public_slug=slug)
        .returning(Business.id)
        .execution_options(synchronize_session="fetch")
    )
    try:
        # A savepoint, so the session stays usable when the address is taken.
        async with session.begin_nested():
            changed = (await session.execute(statement)).scalar_one_or_none()
    except IntegrityError as error:
        if getattr(error.orig, "sqlstate", None) != UNIQUE_VIOLATION:
            raise
        return "taken"
    return "already_set" if changed is None else "set"


async def insert_unless_owned(session: AsyncSession, owner_user_id: str) -> Business | None:
    """Creates the owner's business, or returns None if they already have one."""
    statement = (
        insert(Business)
        .values(owner_user_id=owner_user_id)
        .on_conflict_do_nothing(index_elements=[Business.owner_user_id])
        .returning(Business)
    )
    return (await session.execute(statement)).scalar_one_or_none()
