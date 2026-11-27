"""The business_id filter of every conversations query, tested on its own: these
sessions connect as the owner role, which Row-Level Security doesn't apply to,
so only the WHERE clause keeps the businesses apart (rules, 16)."""

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.conversations import repository
from askit_api.core.db import create_session_factory
from tests.conversations.seed import SeededConversation

pytestmark = pytest.mark.db


async def test_every_query_is_filtered_by_business_without_row_level_security(
    db_engine: AsyncEngine, two_businesses: tuple[SeededConversation, SeededConversation]
) -> None:
    business_a, business_b = two_businesses

    async with create_session_factory(db_engine)() as session:
        listed = await repository.list_conversations(
            session, business_a.business_id, channel=None, answer=None, before=None, limit=50
        )
        other = await repository.find_conversation(
            session, business_a.business_id, business_b.conversation_id
        )
        other_messages = await repository.list_messages(
            session, business_a.business_id, business_b.conversation_id
        )
        own_messages = await repository.list_messages(
            session, business_a.business_id, business_a.conversation_id
        )

    assert [conversation.id for conversation in listed] == [business_a.conversation_id]
    assert other is None
    assert other_messages == []
    assert [message.id for message in own_messages] == [business_a.message_id]
