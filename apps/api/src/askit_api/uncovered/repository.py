"""Every function takes the business explicitly and filters by it in SQL, on
top of Row-Level Security (rules, 16)."""

from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID

from pydantic import TypeAdapter
from sqlalchemy import and_, func, insert, select, text, update
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.conversations.models import Conversation, Message
from askit_api.conversations.schemas import RefusalKind
from askit_api.uncovered.constants import (
    LOCK_KEY_PREFIX,
    LOCK_TIMEOUT,
    RECORDED_CHANNELS,
    STATEMENT_TIMEOUT,
    GroupStatus,
)
from askit_api.uncovered.models import UncoveredGroup, UncoveredQuestion

# Stored values read back through the same validation as the code's own.
STATUS: TypeAdapter[GroupStatus] = TypeAdapter(GroupStatus)
KIND: TypeAdapter[RefusalKind] = TypeAdapter(RefusalKind)


@dataclass(frozen=True)
class PastRefusal:
    """A refused question no uncovered question holds yet (plan, 8.5a3)."""

    message_id: UUID
    question: str
    language: str
    # Never null for a refusal (ck_messages_reason_when_refused).
    refusal_reason: str | None
    channel: str


@dataclass(frozen=True)
class NearestGroup:
    id: UUID
    status: GroupStatus
    detected_kind: RefusalKind
    # Cosine similarity of the question with the group's first question.
    similarity: float


async def list_unrecorded_refusals(session: AsyncSession, business_id: UUID) -> list[PastRefusal]:
    """The business's refusals on its link, its widget and the demo that no
    uncovered question holds yet, in the order they were asked: the order the
    recorder would have taken them in."""
    statement = (
        select(
            Message.id,
            Message.question,
            Message.language,
            Message.refusal_reason,
            Conversation.channel,
        )
        .join(
            Conversation,
            and_(
                Conversation.business_id == Message.business_id,
                Conversation.id == Message.conversation_id,
            ),
        )
        .outerjoin(
            UncoveredQuestion,
            and_(
                UncoveredQuestion.business_id == Message.business_id,
                UncoveredQuestion.message_id == Message.id,
            ),
        )
        .where(
            Message.business_id == business_id,
            Message.answerable.is_(False),
            Conversation.channel.in_(RECORDED_CHANNELS),
            UncoveredQuestion.id.is_(None),
        )
        .order_by(Message.created_at, Message.id)
    )
    return [
        PastRefusal(
            message_id=row.id,
            question=row.question,
            language=row.language,
            refusal_reason=row.refusal_reason,
            channel=row.channel,
        )
        for row in await session.execute(statement)
    ]


async def limit_waits(session: AsyncSession) -> None:
    """Bounds this transaction's waits, so a busy business or a slow query fails
    the recording instead of holding the visitor's reply (plan, 8.5a2). The
    parameterized form of SET LOCAL: both end with the transaction."""
    await session.execute(
        text(
            "SELECT set_config('lock_timeout', :lock, true),"
            " set_config('statement_timeout', :statement, true)"
        ),
        {"lock": LOCK_TIMEOUT, "statement": STATEMENT_TIMEOUT},
    )


async def lock_business(session: AsyncSession, business_id: UUID) -> None:
    """One recording at a time per business, until the transaction ends, so two
    questions at once can't start two groups for the same thing."""
    await session.execute(
        text("SELECT pg_advisory_xact_lock(hashtextextended(:key, 0))"),
        {"key": f"{LOCK_KEY_PREFIX}{business_id}"},
    )


async def find_nearest_group(
    session: AsyncSession,
    business_id: UUID,
    embedding: Sequence[float],
    *,
    embedding_model: str,
) -> NearestGroup | None:
    """The business's group whose first question is closest to the question,
    among those embedded with the question's model. An exact search: no vector
    index, as for passages (ADR 0006)."""
    distance = UncoveredGroup.embedding.cosine_distance(embedding)
    statement = (
        select(
            UncoveredGroup.id,
            UncoveredGroup.status,
            UncoveredGroup.detected_kind,
            distance.label("distance"),
        )
        .where(
            UncoveredGroup.business_id == business_id,
            UncoveredGroup.embedding_model == embedding_model,
        )
        # The id breaks ties, so the same question always finds the same group.
        .order_by(distance, UncoveredGroup.id)
        .limit(1)
    )
    row = (await session.execute(statement)).one_or_none()
    if row is None:
        return None
    return NearestGroup(
        id=row.id,
        status=STATUS.validate_python(row.status),
        detected_kind=KIND.validate_python(row.detected_kind),
        similarity=1.0 - row.distance,
    )


async def add_group(
    session: AsyncSession,
    business_id: UUID,
    *,
    embedding: Sequence[float],
    embedding_model: str,
    kind: RefusalKind,
) -> UUID:
    """A new group, open, with the question's vector as its anchor."""
    group = UncoveredGroup(
        business_id=business_id,
        embedding=list(embedding),
        embedding_model=embedding_model,
        detected_kind=kind,
    )
    session.add(group)
    await session.flush()
    return group.id


async def update_group(
    session: AsyncSession,
    business_id: UUID,
    group_id: UUID,
    *,
    status: GroupStatus,
    detected_kind: RefusalKind,
    is_status_changed: bool,
) -> None:
    values: dict[str, object] = {"status": status, "detected_kind": detected_kind}
    if is_status_changed:
        values["status_changed_at"] = func.now()
    await session.execute(
        update(UncoveredGroup)
        .where(UncoveredGroup.business_id == business_id, UncoveredGroup.id == group_id)
        .values(values)
    )


async def add_question(
    session: AsyncSession,
    business_id: UUID,
    group_id: UUID,
    *,
    message_id: UUID,
    channel: str,
    language: str,
    refusal_reason: str,
) -> None:
    """The question in its group, asked when its message was."""
    asked_at = (
        select(Message.created_at)
        .where(Message.business_id == business_id, Message.id == message_id)
        .scalar_subquery()
    )
    await session.execute(
        insert(UncoveredQuestion).values(
            business_id=business_id,
            group_id=group_id,
            message_id=message_id,
            channel=channel,
            language=language,
            refusal_reason=refusal_reason,
            asked_at=asked_at,
        )
    )
