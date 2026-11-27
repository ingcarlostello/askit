"""The business_id filter of the nearest-group search, tested on its own: this
session connects as the owner role, which Row-Level Security doesn't apply to,
so only the WHERE clause keeps the businesses apart (rules, 16)."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.core.db import create_session_factory
from askit_api.uncovered import repository
from tests.retrieval.seed import vector
from tests.uncovered.seed import Asked, GroupSetup, add_business, add_faq, add_group, seed_refusals

pytestmark = pytest.mark.db

NOW = datetime(2026, 11, 27, 15, 0, tzinfo=UTC)


async def test_the_nearest_group_is_searched_inside_the_business_without_row_level_security(
    db_engine: AsyncEngine,
) -> None:
    async with db_engine.begin() as connection:
        business_a = await seed_refusals(connection, "user_owner_a", 1)
        business_b = await seed_refusals(connection, "user_owner_b", 1)
    question = vector(1.0)

    async with create_session_factory(db_engine)() as session:
        # Business B's group points exactly at the question; A's doesn't.
        await repository.add_group(
            session,
            business_b.business_id,
            embedding=question,
            embedding_model="fake-embeddings",
            kind="not_documented",
        )
        own = await repository.add_group(
            session,
            business_a.business_id,
            embedding=vector(1.0, 1.0),
            embedding_model="fake-embeddings",
            kind="not_documented",
        )
        nearest = await repository.find_nearest_group(
            session, business_a.business_id, question, embedding_model="fake-embeddings"
        )

    assert nearest is not None
    assert nearest.id == own
    assert nearest.similarity == pytest.approx(0.707, abs=0.001)


async def test_the_owner_s_reads_stay_inside_the_business_without_row_level_security(
    db_engine: AsyncEngine,
) -> None:
    asked = [Asked("¿Tienen parqueadero?", NOW - timedelta(days=1))]
    async with db_engine.begin() as connection:
        esquina = await add_business(connection, "user_owner_a")
        fogon = await add_business(connection, "user_owner_b")
        # No group of its own.
        terraza = await add_business(connection, "user_terraza_admin")
        own = await add_group(connection, esquina, asked)
        their_faq = await add_faq(connection, fogon)
        theirs = await add_group(
            connection,
            fogon,
            asked,
            GroupSetup(status="resolved", resolved_by="faq", faq_document_id=their_faq),
        )
    since = NOW - timedelta(days=30)

    async with create_session_factory(db_engine)() as session:
        counts = await repository.count_open_groups(session, esquina)
        listed = await repository.list_groups(
            session, esquina, kind="not_documented", status="open", since=since, limit=10
        )
        resolved = await repository.list_groups(
            session, esquina, kind="not_documented", status="resolved", since=since, limit=10
        )
        found = await repository.find_group(session, esquina, theirs.id)
        wordings = await repository.list_wordings(session, esquina, theirs.id, limit=10)
        faq = await repository.find_faq(session, esquina, their_faq)
        hours = await repository.count_questions_by_hour(
            session, esquina, kind="not_documented", since=since
        )
        has_groups = await repository.has_groups(session, terraza)

    assert has_groups is False
    assert counts == {"not_documented": 1}
    assert [group.id for group in listed] == [own.id]
    assert (resolved, found, wordings, faq) == ([], None, [], None)
    assert [hour.count for hour in hours] == [1]
