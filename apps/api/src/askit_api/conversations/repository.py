"""Every function takes the business explicitly and filters by it in SQL, on
top of Row-Level Security (rules, 16)."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import and_, distinct, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from askit_api.conversations.constants import OFF_TOPIC_REASONS
from askit_api.conversations.helpers import ConversationCursor
from askit_api.conversations.models import Conversation, Message
from askit_api.conversations.schemas import AnswerFilter


@dataclass(frozen=True)
class AnswerUsage:
    """What an answer took, retries included (rules, 17)."""

    # Null when the model wasn't called (no passage found).
    model: str | None
    prompt_version: str | None
    llm_calls: int
    input_tokens: int
    cached_input_tokens: int
    output_tokens: int
    cost_micro_usd: int
    latency_ms: int


@dataclass(frozen=True)
class NewMessage:
    question: str
    answerable: bool
    answer: str
    language: str
    refusal_reason: str | None
    citations: list[dict[str, object]]
    usage: AnswerUsage
    without_documents: dict[str, object] | None


@dataclass(frozen=True)
class ConversationSummary:
    id: UUID
    channel: str
    created_at: datetime
    updated_at: datetime
    first_question: str
    message_count: int
    answered_count: int
    not_documented_count: int
    off_topic_count: int
    languages: list[str]


async def find_conversation(
    session: AsyncSession, business_id: UUID, conversation_id: UUID, *, for_update: bool = False
) -> Conversation | None:
    statement = select(Conversation).where(
        Conversation.business_id == business_id, Conversation.id == conversation_id
    )
    if for_update:
        statement = statement.with_for_update()
    return (await session.scalars(statement)).one_or_none()


async def add_conversation(session: AsyncSession, business_id: UUID, channel: str) -> Conversation:
    conversation = Conversation(business_id=business_id, channel=channel)
    session.add(conversation)
    await session.flush()
    return conversation


async def add_message(
    session: AsyncSession, conversation: Conversation, message: NewMessage
) -> UUID:
    """Appends the message to the conversation, which the caller has locked,
    and moves the conversation's last-message time."""
    in_conversation = and_(
        Message.business_id == conversation.business_id,
        Message.conversation_id == conversation.id,
    )
    position = await session.scalar(
        select(func.count()).select_from(Message).where(in_conversation)
    )
    usage = message.usage
    row = Message(
        business_id=conversation.business_id,
        conversation_id=conversation.id,
        position=position or 0,
        question=message.question,
        answerable=message.answerable,
        answer=message.answer,
        language=message.language,
        refusal_reason=message.refusal_reason,
        citations=message.citations,
        model=usage.model,
        prompt_version=usage.prompt_version,
        llm_calls=usage.llm_calls,
        input_tokens=usage.input_tokens,
        cached_input_tokens=usage.cached_input_tokens,
        output_tokens=usage.output_tokens,
        cost_micro_usd=usage.cost_micro_usd,
        latency_ms=usage.latency_ms,
        without_documents=message.without_documents,
    )
    session.add(row)
    await session.execute(
        update(Conversation)
        .where(
            Conversation.business_id == conversation.business_id, Conversation.id == conversation.id
        )
        .values(updated_at=func.now())
    )
    await session.flush()
    return row.id


async def list_conversations(
    session: AsyncSession,
    business_id: UUID,
    *,
    channel: str | None,
    answer: AnswerFilter | None,
    before: ConversationCursor | None,
    limit: int,
) -> list[ConversationSummary]:
    """The most recent first, each with its first question and its counts:
    from the start, or those after `before` in that order."""
    # Its own alias: the outer query joins messages too, and only the
    # conversation is shared with it.
    first = aliased(Message)
    first_question = (
        select(first.question)
        .where(first.business_id == business_id, first.conversation_id == Conversation.id)
        .order_by(first.position)
        .limit(1)
        .correlate(Conversation)
        .scalar_subquery()
    )
    is_off_topic = Message.refusal_reason.in_(OFF_TOPIC_REASONS)
    counts = {
        "answered": func.count().filter(Message.answerable),
        "not_documented": func.count().filter(~Message.answerable, ~is_off_topic),
        "off_topic": func.count().filter(is_off_topic),
    }
    statement = (
        select(
            Conversation.id,
            Conversation.channel,
            Conversation.created_at,
            Conversation.updated_at,
            first_question.label("first_question"),
            func.count().label("message_count"),
            counts["answered"].label("answered_count"),
            counts["not_documented"].label("not_documented_count"),
            counts["off_topic"].label("off_topic_count"),
            func.array_agg(distinct(Message.language)).label("languages"),
        )
        .join(
            Message,
            and_(
                Message.business_id == Conversation.business_id,
                Message.conversation_id == Conversation.id,
            ),
        )
        .where(Conversation.business_id == business_id)
        .group_by(Conversation.id)
        .order_by(Conversation.updated_at.desc(), Conversation.id.desc())
        .limit(limit)
    )
    if channel is not None:
        statement = statement.where(Conversation.channel == channel)
    if before is not None:
        # Same time, then lower id: the order's tiebreak, so none is skipped.
        statement = statement.where(
            or_(
                Conversation.updated_at < before.updated_at,
                and_(Conversation.updated_at == before.updated_at, Conversation.id < before.id),
            )
        )
    if answer is not None:
        statement = statement.having(counts[answer] > 0)
    rows = (await session.execute(statement)).all()
    return [
        ConversationSummary(
            id=row.id,
            channel=row.channel,
            created_at=row.created_at,
            updated_at=row.updated_at,
            first_question=row.first_question,
            message_count=row.message_count,
            answered_count=row.answered_count,
            not_documented_count=row.not_documented_count,
            off_topic_count=row.off_topic_count,
            languages=list(row.languages),
        )
        for row in rows
    ]


async def list_all_messages(
    session: AsyncSession, business_id: UUID
) -> list[tuple[Conversation, Message]]:
    """Every message of the business with its conversation, conversation by
    conversation in the order they started, for an export."""
    statement = (
        select(Conversation, Message)
        .join(
            Message,
            and_(
                Message.business_id == Conversation.business_id,
                Message.conversation_id == Conversation.id,
            ),
        )
        .where(Conversation.business_id == business_id)
        .order_by(Conversation.created_at, Conversation.id, Message.position)
    )
    return [(row.Conversation, row.Message) for row in await session.execute(statement)]


async def list_latest_questions(
    session: AsyncSession, business_id: UUID, *, channels: Sequence[str], limit: int
) -> list[tuple[str, Message]]:
    """The most recent questions asked in `channels`, each with its channel."""
    statement = (
        select(Conversation.channel, Message)
        .join(
            Conversation,
            and_(
                Conversation.business_id == Message.business_id,
                Conversation.id == Message.conversation_id,
            ),
        )
        .where(
            Message.business_id == business_id,
            Conversation.business_id == business_id,
            Conversation.channel.in_(channels),
        )
        # The id breaks ties, so two reads give the same order.
        .order_by(Message.created_at.desc(), Message.id)
        .limit(limit)
    )
    return [(row.channel, row.Message) for row in await session.execute(statement)]


async def list_messages(
    session: AsyncSession, business_id: UUID, conversation_id: UUID
) -> Sequence[Message]:
    statement = (
        select(Message)
        .where(Message.business_id == business_id, Message.conversation_id == conversation_id)
        .order_by(Message.position)
    )
    return (await session.scalars(statement)).all()
