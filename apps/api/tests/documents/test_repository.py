"""The business_id filter of every repository query, tested on its own: these
sessions connect as the owner role, which Row-Level Security doesn't apply to,
so only the WHERE clause keeps the businesses apart (rules, 16)."""

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.core.db import create_session_factory
from askit_api.documents import repository
from tests.documents.seed import SeededBusiness

pytestmark = pytest.mark.db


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
