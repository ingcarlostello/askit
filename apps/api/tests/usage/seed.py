"""What Usage counts, written directly as the owner role (no RLS): questions
at known times, the period's counter, documents and Test my bot's day."""

from datetime import date, datetime
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from askit_api.limits.helpers import Period


async def add_question(
    connection: AsyncConnection,
    business_id: UUID,
    asked_at: datetime,
    *,
    channel: str = "link",
    language: str = "es",
    reason: str | None = None,
) -> None:
    """A conversation of one question, answered unless it has a refusal
    `reason`."""
    conversation_id = (
        await connection.execute(
            text(
                "INSERT INTO conversations (business_id, channel, created_at, updated_at)"
                " VALUES (:business_id, :channel, :at, :at) RETURNING id"
            ),
            {"business_id": business_id, "channel": channel, "at": asked_at},
        )
    ).scalar_one()
    await connection.execute(
        text(
            "INSERT INTO messages (business_id, conversation_id, position, question, answerable,"
            " answer, language, refusal_reason, citations, model, prompt_version, llm_calls,"
            " input_tokens, cached_input_tokens, output_tokens, cost_micro_usd, latency_ms,"
            " created_at) VALUES (:business_id, :conversation_id, 0, '¿Abren el domingo?',"
            " :answerable, 'Sí.', :language, :reason, CAST('[]' AS jsonb), 'deepseek-flash',"
            " 'answer.v3', 1, 600, 0, 20, 200, 1500, :at)"
        ),
        {
            "business_id": business_id,
            "conversation_id": conversation_id,
            "answerable": reason is None,
            "language": language,
            "reason": reason,
            "at": asked_at,
        },
    )


async def set_month_count(
    connection: AsyncConnection, business_id: UUID, period: Period, questions: int
) -> None:
    await connection.execute(
        text(
            "INSERT INTO monthly_question_counts (business_id, period_start, period_end,"
            " questions) VALUES (:business_id, :start, :end, :questions)"
        ),
        {
            "business_id": business_id,
            "start": period.start,
            "end": period.end,
            "questions": questions,
        },
    )


async def add_document(connection: AsyncConnection, business_id: UUID, size_bytes: int) -> None:
    await connection.execute(
        text(
            "INSERT INTO documents (business_id, file_name, format, source, size_bytes)"
            " VALUES (:business_id, 'carta.pdf', 'pdf', 'upload', :size)"
        ),
        {"business_id": business_id, "size": size_bytes},
    )


async def set_test_count(
    connection: AsyncConnection, business_id: UUID, day: date, questions: int
) -> None:
    await connection.execute(
        text(
            "INSERT INTO test_question_counts (business_id, day, questions)"
            " VALUES (:business_id, :day, :questions)"
        ),
        {"business_id": business_id, "day": day, "questions": questions},
    )
