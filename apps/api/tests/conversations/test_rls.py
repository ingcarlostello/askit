"""Row-Level Security on conversations and messages, tested on its own: the
queries here are deliberately unfiltered, so only the policies keep businesses
apart (rules, 16)."""

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.conversations.models import Conversation, Message
from askit_api.core.db import bind_business
from tests.conversations.seed import SeededConversation

pytestmark = pytest.mark.db

type Sessions = async_sessionmaker[AsyncSession]
type Pair = tuple[SeededConversation, SeededConversation]


async def test_a_bound_session_sees_only_its_business_conversations(
    app_sessions: Sessions, two_businesses: Pair
) -> None:
    business_a, _ = two_businesses

    async with app_sessions() as session:
        await bind_business(session, business_a.business_id)
        conversations = set((await session.scalars(select(Conversation.id))).all())
        messages = set((await session.scalars(select(Message.id))).all())

    assert conversations == {business_a.conversation_id}
    assert messages == {business_a.message_id}


async def test_an_unbound_session_sees_no_conversation(
    app_sessions: Sessions, two_businesses: Pair
) -> None:
    async with app_sessions() as session:
        conversations = (await session.scalars(select(Conversation.id))).all()
        messages = (await session.scalars(select(Message.id))).all()

    assert conversations == messages == []


async def test_a_bound_session_cannot_start_a_conversation_for_another_business(
    app_sessions: Sessions, two_businesses: Pair
) -> None:
    business_a, business_b = two_businesses

    async with app_sessions() as session:
        await bind_business(session, business_a.business_id)
        session.add(Conversation(business_id=business_b.business_id, channel="test"))
        with pytest.raises(DBAPIError, match="row-level security"):
            await session.flush()


async def test_a_message_cannot_join_another_business_conversation(
    db_engine: AsyncEngine, two_businesses: Pair
) -> None:
    business_a, business_b = two_businesses

    with pytest.raises(IntegrityError):
        async with db_engine.begin() as connection:
            await connection.execute(
                text(
                    "INSERT INTO messages (business_id, conversation_id, position, question,"
                    " answerable, answer, language, refusal_reason, citations, llm_calls,"
                    " input_tokens, cached_input_tokens, output_tokens, cost_micro_usd,"
                    " latency_ms) VALUES (:business_id, :conversation_id, 1, 'x', false, 'x',"
                    " 'en', 'NO_PASSAGES', CAST('[]' AS jsonb), 0, 0, 0, 0, 0, 0)"
                ),
                {
                    "business_id": business_a.business_id,
                    "conversation_id": business_b.conversation_id,
                },
            )


async def test_the_app_role_cannot_change_or_delete_a_message(
    app_sessions: Sessions, two_businesses: Pair
) -> None:
    """A message is the record of what was answered: written once."""
    business_a, _ = two_businesses

    async with app_sessions() as session:
        await bind_business(session, business_a.business_id)
        with pytest.raises(DBAPIError, match="permission denied"):
            await session.execute(text("DELETE FROM messages"))
