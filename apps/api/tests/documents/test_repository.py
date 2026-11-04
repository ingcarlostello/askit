"""The business_id filter of every repository query, tested on its own: these
sessions connect as the owner role, which Row-Level Security doesn't apply to,
so only the WHERE clause keeps the businesses apart (rules, 16)."""

from datetime import timedelta

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.core.db import create_session_factory
from askit_api.documents import repository
from tests.documents.seed import SeededBusiness

pytestmark = pytest.mark.db

# Both businesses' documents: a run that started an hour ago and never ended.
DEAD_RUNS = (
    "UPDATE documents SET status = 'processing', error_code = NULL,"
    " processing_attempts = :attempts, processing_started_at = now() - interval '1 hour'"
)


async def test_every_query_is_filtered_by_business_without_row_level_security(
    db_engine: AsyncEngine, businesses: tuple[SeededBusiness, SeededBusiness]
) -> None:
    business_a, business_b = businesses

    async with create_session_factory(db_engine)() as session:
        listed = await repository.list_documents(session, business_a.id)
        used = await repository.storage_used(session, business_a.id)
        other = await repository.find_document(session, business_a.id, business_b.document_id)
        own = await repository.find_document(session, business_a.id, business_a.document_id)

    assert [document.id for document in listed] == [business_a.document_id]
    assert used == 1024
    assert other is None
    assert own is not None


async def test_processing_queries_are_filtered_by_business_without_row_level_security(
    db_engine: AsyncEngine, businesses: tuple[SeededBusiness, SeededBusiness]
) -> None:
    business_a, business_b = businesses
    queued_for, running_for = timedelta(minutes=2), timedelta(minutes=15)

    async with create_session_factory(db_engine)() as session:
        claimed = await repository.claim_document(session, business_a.id, business_b.document_id)
        await session.execute(text(DEAD_RUNS), {"attempts": 1})
        requeued = await repository.requeue_stuck_documents(
            session, business_a.id, queued_for=queued_for, running_for=running_for, max_attempts=3
        )
        await session.execute(text(DEAD_RUNS), {"attempts": 3})
        failed = await repository.fail_stuck_documents(
            session, business_a.id, running_for=running_for, max_attempts=3
        )

    assert claimed is None
    assert requeued == failed == [business_a.document_id]
