"""Row-Level Security and grants on channel_settings (migrations 0010 and 0011):
askit_app only reads and writes the row of the business bound to the
transaction, from the dashboard's Widget & link section (plan, 8.3). The
queries here are deliberately unfiltered, so only the policy keeps businesses
apart (rules, 16)."""

from uuid import UUID

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError, IntegrityError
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


async def test_a_bound_session_changes_only_its_business_settings(
    app_sessions: Sessions, db_engine: AsyncEngine, two_settings: tuple[UUID, UUID]
) -> None:
    terraza, fogon = two_settings

    async with app_sessions() as session:
        await bind_business(session, fogon)
        updated = list(
            await session.scalars(
                text("UPDATE channel_settings SET link_enabled = true RETURNING business_id")
            )
        )
        await session.commit()
    async with db_engine.connect() as connection:
        rows = await connection.execute(
            text("SELECT business_id, link_enabled FROM channel_settings")
        )
        links = {row.business_id: row.link_enabled for row in rows}

    assert updated == [fogon]
    assert links == {terraza: True, fogon: True}


async def test_a_bound_session_cannot_write_another_business_settings(
    app_sessions: Sessions, db_engine: AsyncEngine, two_settings: tuple[UUID, UUID]
) -> None:
    _, fogon = two_settings
    async with db_engine.begin() as connection:
        other = await seed_business(connection, "user_owner_fogon")

    async with app_sessions() as session:
        await bind_business(session, fogon)
        with pytest.raises(DBAPIError, match="row-level security"):
            await session.execute(
                text("INSERT INTO channel_settings (business_id) VALUES (:id)"), {"id": other}
            )


async def test_a_new_row_has_its_link_off_and_its_widget_on_in_lime_on_the_right(
    db_engine: AsyncEngine,
) -> None:
    async with db_engine.begin() as connection:
        business = await seed_business(connection, "user_owner_a")
        await connection.execute(
            text("INSERT INTO channel_settings (business_id) VALUES (:id)"), {"id": business}
        )
        row = (
            await connection.execute(
                text(
                    "SELECT link_enabled, widget_enabled, widget_color, widget_position,"
                    " allowed_origins FROM channel_settings"
                )
            )
        ).one()

    assert tuple(row) == (False, True, "#c7f33c", "right", [])


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE channel_settings SET widget_color = '#C7F33C'",
        "UPDATE channel_settings SET widget_color = 'lime'",
        "UPDATE channel_settings SET widget_position = 'top'",
        "UPDATE channel_settings"
        " SET allowed_origins = array_fill('https://laterraza.co'::varchar, ARRAY[21])",
    ],
)
async def test_the_widget_settings_keep_their_shape(
    db_engine: AsyncEngine, two_settings: tuple[UUID, UUID], statement: str
) -> None:
    with pytest.raises(IntegrityError, match="ck_channel_settings"):
        async with db_engine.begin() as connection:
            await connection.execute(text(statement))
