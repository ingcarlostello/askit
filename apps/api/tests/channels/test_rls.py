"""Row-Level Security and grants on channel_settings (migration 0010): askit_app
only reads the row of the business bound to the transaction, and only the owner
role turns a link on or off (scripts/set_public_link.py). The queries here are
deliberately unfiltered, so only the policy keeps businesses apart (rules, 16)."""

from uuid import UUID

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.channels.models import ChannelSettings
from askit_api.core.db import bind_business
from tests.suggestions.seed import seed_business

pytestmark = pytest.mark.db

type Sessions = async_sessionmaker[AsyncSession]


@pytest.fixture
async def two_settings(db_engine: AsyncEngine) -> tuple[UUID, UUID]:
    """One business with its link on, another with it off."""
    async with db_engine.begin() as connection:
        terraza = await seed_business(connection, "user_owner_a")
        fogon = await seed_business(connection, "user_owner_b")
        await connection.execute(
            text(
                "INSERT INTO channel_settings (business_id, link_enabled)"
                " VALUES (:terraza, true), (:fogon, false)"
            ),
            {"terraza": terraza, "fogon": fogon},
        )
    return terraza, fogon


async def test_a_bound_session_reads_only_its_business_settings(
    app_sessions: Sessions, two_settings: tuple[UUID, UUID]
) -> None:
    terraza, _ = two_settings

    async with app_sessions() as session:
        await bind_business(session, terraza)
        found = (
            await session.execute(select(ChannelSettings.business_id, ChannelSettings.link_enabled))
        ).all()

    assert found == [(terraza, True)]


async def test_an_unbound_session_reads_no_settings(
    app_sessions: Sessions, two_settings: tuple[UUID, UUID]
) -> None:
    async with app_sessions() as session:
        found = (await session.scalars(select(ChannelSettings.business_id))).all()

    assert found == []


async def test_the_app_role_cannot_turn_a_link_on(
    app_sessions: Sessions, two_settings: tuple[UUID, UUID]
) -> None:
    _, fogon = two_settings

    async with app_sessions() as session:
        await bind_business(session, fogon)
        with pytest.raises(DBAPIError, match="permission denied"):
            await session.execute(text("UPDATE channel_settings SET link_enabled = true"))


async def test_a_link_is_off_until_turned_on(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        business = await seed_business(connection, "user_owner_a")
        await connection.execute(
            text("INSERT INTO channel_settings (business_id) VALUES (:id)"), {"id": business}
        )
        is_enabled = await connection.scalar(text("SELECT link_enabled FROM channel_settings"))

    assert is_enabled is False
