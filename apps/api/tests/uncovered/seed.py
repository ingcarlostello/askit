"""A business's refused questions and its uncovered groups, written directly
as the owner role (no RLS), so a test knows what the recorder starts from."""

from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from askit_api.chat.answering import AnswerTimings, DocumentsAnswer
from askit_api.chat.helpers import RefusalReason
from askit_api.conversations.repository import AnswerUsage
from tests.conftest import FakeEmbeddings


@dataclass(frozen=True)
class SeededRefusals:
    business_id: UUID
    message_ids: list[UUID]


async def add_business(connection: AsyncConnection, owner_user_id: str) -> UUID:
    business_id: UUID = (
        await connection.execute(
            text("INSERT INTO businesses (owner_user_id) VALUES (:owner) RETURNING id"),
            {"owner": owner_user_id},
        )
    ).scalar_one()
    return business_id


async def add_chat(
    connection: AsyncConnection,
    business_id: UUID,
    questions: Sequence[str],
    *,
    channel: str = "link",
    answerable: bool = False,
) -> list[UUID]:
    """A conversation in `channel` with one message per question, all refused
    as not documented unless `answerable`."""
    conversation_id = (
        await connection.execute(
            text(
                "INSERT INTO conversations (business_id, channel) VALUES (:business_id, :channel)"
                " RETURNING id"
            ),
            {"business_id": business_id, "channel": channel},
        )
    ).scalar_one()
    return [
        (
            await connection.execute(
                text(
                    "INSERT INTO messages (business_id, conversation_id, position, question,"
                    " answerable, answer, language, refusal_reason, citations, llm_calls,"
                    " input_tokens, cached_input_tokens, output_tokens, cost_micro_usd,"
                    " latency_ms) VALUES (:business_id, :conversation_id, :position, :question,"
                    " :answerable, 'Eso no está en mi base de datos.', 'es', :reason,"
                    " CAST('[]' AS jsonb), 0, 0, 0, 0, 0, 0) RETURNING id"
                ),
                {
                    "business_id": business_id,
                    "conversation_id": conversation_id,
                    "position": position,
                    "question": question,
                    "answerable": answerable,
                    "reason": None if answerable else "NOT_ANSWERABLE",
                },
            )
        ).scalar_one()
        for position, question in enumerate(questions)
    ]


async def seed_refusals(
    connection: AsyncConnection, owner_user_id: str, count: int, *, channel: str = "link"
) -> SeededRefusals:
    """A business with one conversation of `count` refused questions."""
    business_id = await add_business(connection, owner_user_id)
    questions = ["¿Tienen parqueadero?"] * count
    message_ids = await add_chat(connection, business_id, questions, channel=channel)
    return SeededRefusals(business_id=business_id, message_ids=message_ids)


def refusal(
    embedding: Sequence[float],
    reason: RefusalReason = "NOT_ANSWERABLE",
    *,
    model: str = FakeEmbeddings.model,
) -> DocumentsAnswer:
    """A refused answer, with the question's vector its search computed."""
    return DocumentsAnswer(
        answerable=False,
        answer="Eso no está en mi base de datos.",
        language="es",
        refusal_reason=reason,
        passages=[],
        usage=AnswerUsage(
            model=None,
            prompt_version=None,
            llm_calls=0,
            input_tokens=0,
            cached_input_tokens=0,
            output_tokens=0,
            cost_micro_usd=0,
            latency_ms=0,
        ),
        timings=AnswerTimings(embedding_ms=0, search_ms=0, model_ms=0, total_ms=0),
        question_embedding=list(embedding),
        embedding_model=model,
    )
