"""Row-Level Security on assistant_settings, tested on its own: the queries
here are deliberately unfiltered, so only the policy keeps businesses apart
(rules, 16)."""

from uuid import UUID

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.assistant.models import AssistantSettings
from askit_api.core.db import bind_business
from tests.assistant.seed import seed_settings
from tests.suggestions.seed import seed_business

pytestmark = pytest.mark.db

type Sessions = async_sessionmaker[AsyncSession]


@pytest.fixture
async def two_businesses(db_engine: AsyncEngine) -> tuple[UUID, UUID]:
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")
        fogon = await seed_business(connection, "user_owner_b")
        await seed_settings(connection, terraza, "La Terraza")
        await seed_settings(connection, fogon, "El Fogón")
    return terraza, fogon


async def test_a_bound_session_sees_only_its_business_settings(
    app_sessions: Sessions, two_businesses: tuple[UUID, UUID]
) -> None:
    terraza, _ = two_businesses

    async with app_sessions() as session:
        await bind_business(session, terraza)
        names = (await session.scalars(select(AssistantSettings.name))).all()

    assert names == ["La Terraza"]


async def test_an_unbound_session_sees_no_settings(
    app_sessions: Sessions, two_businesses: tuple[UUID, UUID]
) -> None:
    async with app_sessions() as session:
        names = (await session.scalars(select(AssistantSettings.name))).all()

    assert names == []


async def test_a_bound_session_cannot_change_another_business_settings(
    app_sessions: Sessions, two_businesses: tuple[UUID, UUID], db_engine: AsyncEngine
) -> None:
    terraza, fogon = two_businesses

    async with app_sessions() as session:
        await bind_business(session, terraza)
        changed = await session.execute(
            text("UPDATE assistant_settings SET name = 'Otro' WHERE business_id = :id"),
            {"id": fogon},
        )
        await session.commit()

    # The policy hides the row, so the update finds nothing to change.
    assert getattr(changed, "rowcount", None) == 0
    async with db_engine.connect() as connection:
        name = await connection.scalar(
            text("SELECT name FROM assistant_settings WHERE business_id = :id"), {"id": fogon}
        )
    assert name == "El Fogón"


async def test_a_bound_session_cannot_write_settings_for_another_business(
    app_sessions: Sessions, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")
        fogon = await seed_business(connection, "user_owner_b")

    async with app_sessions() as session:
        await bind_business(session, terraza)
        session.add(AssistantSettings(business_id=fogon, name="Otro"))
        with pytest.raises(DBAPIError, match="row-level security"):
            await session.flush()


async def test_the_app_role_cannot_delete_settings(
    app_sessions: Sessions, two_businesses: tuple[UUID, UUID]
) -> None:
    """They go away only with their business."""
    terraza, _ = two_businesses

    async with app_sessions() as session:
        await bind_business(session, terraza)
        with pytest.raises(DBAPIError, match="permission denied"):
            await session.execute(text("DELETE FROM assistant_settings"))
