"""Every function takes the business explicitly and filters by it in SQL, on
top of Row-Level Security (rules, 16)."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant.models import AssistantSettings


async def find_settings(session: AsyncSession, business_id: UUID) -> AssistantSettings | None:
    """None until the owner saves the Assistant for the first time."""
    statement = select(AssistantSettings).where(AssistantSettings.business_id == business_id)
    return (await session.scalars(statement)).one_or_none()


async def save_settings(
    session: AsyncSession,
    business_id: UUID,
    *,
    name: str | None,
    greeting_en: str | None,
    greeting_es: str | None,
    contact_kind: str | None,
    contact_value: str | None,
) -> AssistantSettings:
    """Creates the business's row or replaces what it holds; the suggested
    questions stay as they are."""
    values = {
        "name": name,
        "greeting_en": greeting_en,
        "greeting_es": greeting_es,
        "contact_kind": contact_kind,
        "contact_value": contact_value,
    }
    statement = (
        insert(AssistantSettings)
        .values(business_id=business_id, **values)
        .on_conflict_do_update(
            index_elements=[AssistantSettings.business_id],
            set_={**values, "updated_at": func.now()},
            where=AssistantSettings.business_id == business_id,
        )
        .returning(AssistantSettings)
        # The row comes back as saved, even if this session had read it before.
        .execution_options(populate_existing=True)
    )
    return (await session.scalars(statement)).one()
