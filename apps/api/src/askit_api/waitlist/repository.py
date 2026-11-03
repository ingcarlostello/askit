from dataclasses import asdict, dataclass
from datetime import datetime
from uuid import UUID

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
