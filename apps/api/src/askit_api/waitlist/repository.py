from dataclasses import asdict, dataclass
from datetime import datetime
from typing import cast
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.core.i18n import Locale
from askit_api.waitlist.models import WaitlistEntry
from askit_api.waitlist.schemas import BusinessType


@dataclass(frozen=True)
class NewWaitlistEntry:
    name: str
    email: str
    business_type: BusinessType | None
    locale: Locale
    consented_at: datetime
    policy_version: str


async def insert_unless_listed(session: AsyncSession, entry: NewWaitlistEntry) -> UUID | None:
    """Adds the entry and returns its id, or None if the email is already listed.

    The existing entry is left untouched: a second sign-up can't overwrite
    someone else's name or language.
    """
    statement = (
        insert(WaitlistEntry)
        .values(**asdict(entry))
        .on_conflict_do_nothing(index_elements=[WaitlistEntry.email])
        .returning(WaitlistEntry.id)
    )
    result = await session.execute(statement)
    return result.scalar_one_or_none()


@dataclass(frozen=True)
class LaunchEmailRecipient:
    id: UUID
    name: str
    email: str
    locale: Locale


async def recipients_without_launch_email(
    session: AsyncSession, limit: int
) -> list[LaunchEmailRecipient]:
    """The oldest entries that haven't had the launch email, up to limit."""
    rows = await session.execute(
        select(WaitlistEntry.id, WaitlistEntry.name, WaitlistEntry.email, WaitlistEntry.locale)
        .where(WaitlistEntry.launch_email_sent_at.is_(None))
        .order_by(WaitlistEntry.created_at, WaitlistEntry.id)
        .limit(limit)
    )
    return [
        # Safe: the table's check constraint only allows 'en' and 'es'.
        LaunchEmailRecipient(
            id=row.id, name=row.name, email=row.email, locale=cast(Locale, row.locale)
        )
        for row in rows
    ]


async def count_without_launch_email(session: AsyncSession) -> dict[str, int]:
    """How many entries haven't had the launch email, per language."""
    rows = await session.execute(
        select(WaitlistEntry.locale, func.count())
        .where(WaitlistEntry.launch_email_sent_at.is_(None))
        .group_by(WaitlistEntry.locale)
    )
    return {locale: count for locale, count in rows}


async def mark_launch_email_sent(session: AsyncSession, entry_id: UUID, sent_at: datetime) -> None:
    await session.execute(
        update(WaitlistEntry)
        .where(WaitlistEntry.id == entry_id)
        .values(launch_email_sent_at=sent_at)
    )
