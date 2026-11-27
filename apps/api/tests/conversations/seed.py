"""A business with one conversation of one refused question, a test chat
unless told otherwise, written directly as the owner role (no RLS): the
starting point of the isolation tests."""

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection


@dataclass(frozen=True)
class SeededConversation:
    business_id: UUID
    conversation_id: UUID
    message_id: UUID


async def seed_conversation(
    connection: AsyncConnection, owner_user_id: str, *, channel: str = "test"
) -> SeededConversation:
    business_id = (
        await connection.execute(
            text("INSERT INTO businesses (owner_user_id) VALUES (:owner) RETURNING id"),
            {"owner": owner_user_id},
        )
    ).scalar_one()
    conversation_id = (
        await connection.execute(
            text(
                "INSERT INTO conversations (business_id, channel) VALUES (:business_id, :channel)"
                " RETURNING id"
            ),
            {"business_id": business_id, "channel": channel},
        )
    ).scalar_one()
    message_id = (
        await connection.execute(
            text(
                "INSERT INTO messages (business_id, conversation_id, position, question,"
                " answerable, answer, language, refusal_reason, citations, model, prompt_version,"
                " llm_calls, input_tokens, cached_input_tokens, output_tokens, cost_micro_usd,"
                " latency_ms) VALUES (:business_id, :conversation_id, 0, 'Do you have parking?',"
                " false, 'That''s not in my database.', 'en', 'NOT_ANSWERABLE',"
                " CAST('[]' AS jsonb), 'deepseek-flash', 'answer.v1', 1, 600, 0, 20, 200, 1500)"
                " RETURNING id"
            ),
            {"business_id": business_id, "conversation_id": conversation_id},
        )
    ).scalar_one()
    return SeededConversation(
        business_id=business_id, conversation_id=conversation_id, message_id=message_id
    )


async def seed_conversations(connection: AsyncConnection, owner_user_id: str, count: int) -> None:
    """A business with `count` test chats of one refused question, two by two
    at the same last-message time, a minute apart: pages have to break ties."""
    business_id = (
        await connection.execute(
            text("INSERT INTO businesses (owner_user_id) VALUES (:owner) RETURNING id"),
            {"owner": owner_user_id},
        )
    ).scalar_one()
    await connection.execute(
        text(
            "WITH chats AS (INSERT INTO conversations (business_id, channel, updated_at)"
            " SELECT :business_id, 'test', now() - (n / 2) * interval '1 minute'"
            " FROM generate_series(0, :count - 1) AS n RETURNING id)"
            " INSERT INTO messages (business_id, conversation_id, position, question, answerable,"
            " answer, language, refusal_reason, citations, model, prompt_version, llm_calls,"
            " input_tokens, cached_input_tokens, output_tokens, cost_micro_usd, latency_ms)"
            " SELECT :business_id, id, 0, 'Do you have parking?', false,"
            " 'That''s not in my database.', 'en', 'NOT_ANSWERABLE', CAST('[]' AS jsonb),"
            " 'deepseek-flash', 'answer.v1', 1, 600, 0, 20, 200, 1500 FROM chats"
        ),
        {"business_id": business_id, "count": count},
    )
