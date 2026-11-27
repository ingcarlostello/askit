"""A business's refused questions and its uncovered groups, written directly
as the owner role (no RLS), so a test knows what the recorder starts from."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from askit_api.chat.answering import AnswerTimings, DocumentsAnswer
from askit_api.chat.helpers import RefusalReason
from askit_api.conversations.repository import AnswerUsage
from tests.conftest import FakeEmbeddings
from tests.retrieval.seed import vector


@dataclass(frozen=True)
class SeededRefusals:
    business_id: UUID
    message_ids: list[UUID]


@dataclass(frozen=True)
class Asked:
    """A refused question of a group, as it came in."""

    question: str
    asked_at: datetime
    channel: str = "link"
    language: str = "es"
    reason: str = "NOT_ANSWERABLE"


@dataclass(frozen=True)
class SeededGroup:
    id: UUID
    # One per question, in the order given.
    message_ids: list[UUID]
    conversation_ids: list[UUID]


@dataclass(frozen=True)
class GroupSetup:
    """What the owner and later answers made of a group (plan, 8.5b)."""

    detected_kind: str = "not_documented"
    owner_kind: str | None = None
    status: str = "open"
    resolved_by: str | None = None
    faq_document_id: UUID | None = None
    hits_since_resolved: int = 0
    # None: when the group was added.
    status_changed_at: datetime | None = None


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


async def add_group(
    connection: AsyncConnection,
    business_id: UUID,
    asked: Sequence[Asked],
    state: GroupSetup | None = None,
) -> SeededGroup:
    """A group with its questions, each in a conversation of its own and asked
    when `asked` says, as the recorder would have left them."""
    state = state or GroupSetup()
    group_id: UUID = (
        await connection.execute(
            text(
                "INSERT INTO uncovered_groups (business_id, embedding, embedding_model,"
                " detected_kind, owner_kind, status, resolved_by, faq_document_id,"
                " hits_since_resolved, status_changed_at) VALUES (:business_id,"
                " CAST(:embedding AS vector), :model, :detected_kind, :owner_kind, :status,"
                " :resolved_by, :faq_document_id, :hits, COALESCE(:changed_at, now()))"
                " RETURNING id"
            ),
            {
                "business_id": business_id,
                "embedding": "[" + ",".join(str(value) for value in vector(1.0)) + "]",
                "model": FakeEmbeddings.model,
                "detected_kind": state.detected_kind,
                "owner_kind": state.owner_kind,
                "status": state.status,
                "resolved_by": state.resolved_by,
                "faq_document_id": state.faq_document_id,
                "hits": state.hits_since_resolved,
                "changed_at": state.status_changed_at,
            },
        )
    ).scalar_one()
    message_ids: list[UUID] = []
    conversation_ids: list[UUID] = []
    for question in asked:
        conversation_id: UUID = (
            await connection.execute(
                text(
                    "INSERT INTO conversations (business_id, channel, created_at, updated_at)"
                    " VALUES (:business_id, :channel, :at, :at) RETURNING id"
                ),
                {"business_id": business_id, "channel": question.channel, "at": question.asked_at},
            )
        ).scalar_one()
        message_id: UUID = (
            await connection.execute(
                text(
                    "INSERT INTO messages (business_id, conversation_id, position, question,"
                    " answerable, answer, language, refusal_reason, citations, llm_calls,"
                    " input_tokens, cached_input_tokens, output_tokens, cost_micro_usd,"
                    " latency_ms, created_at) VALUES (:business_id, :conversation_id, 0,"
                    " :question, false, 'Eso no está en mi base de datos.', :language, :reason,"
                    " CAST('[]' AS jsonb), 0, 0, 0, 0, 0, 0, :at) RETURNING id"
                ),
                {
                    "business_id": business_id,
                    "conversation_id": conversation_id,
                    "question": question.question,
                    "language": question.language,
                    "reason": question.reason,
                    "at": question.asked_at,
                },
            )
        ).scalar_one()
        await connection.execute(
            text(
                "INSERT INTO uncovered_questions (business_id, group_id, message_id, channel,"
                " language, refusal_reason, asked_at) VALUES (:business_id, :group_id,"
                " :message_id, :channel, :language, :reason, :at)"
            ),
            {
                "business_id": business_id,
                "group_id": group_id,
                "message_id": message_id,
                "channel": question.channel,
                "language": question.language,
                "reason": question.reason,
                "at": question.asked_at,
            },
        )
        message_ids.append(message_id)
        conversation_ids.append(conversation_id)
    return SeededGroup(id=group_id, message_ids=message_ids, conversation_ids=conversation_ids)


async def add_faq(connection: AsyncConnection, business_id: UUID, *, status: str = "ready") -> UUID:
    """A pasted FAQ, as "Answer it" saves one: ready with one passage, pending,
    or in error."""
    document_id: UUID = (
        await connection.execute(
            text(
                "INSERT INTO documents (business_id, file_name, format, source, size_bytes,"
                " status, error_code, chunk_count) VALUES (:business_id,"
                " 'FAQ · ¿Tienen parqueadero?', 'md', 'paste', 120, :status, :error_code,"
                " :chunk_count) RETURNING id"
            ),
            {
                "business_id": business_id,
                "status": status,
                "error_code": "NO_EXTRACTABLE_TEXT" if status == "error" else None,
                "chunk_count": 1 if status == "ready" else 0,
            },
        )
    ).scalar_one()
    return document_id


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
