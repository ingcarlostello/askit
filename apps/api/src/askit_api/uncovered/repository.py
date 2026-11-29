"""Every function takes the business explicitly and filters by it in SQL, on
top of Row-Level Security (rules, 16)."""

from collections.abc import Sequence
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Final
from uuid import UUID

from pydantic import TypeAdapter
from sqlalchemy import (
    ColumnElement,
    and_,
    distinct,
    func,
    insert,
    literal_column,
    select,
    text,
    true,
    update,
)
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from askit_api.conversations.models import Conversation, Message
from askit_api.conversations.schemas import RefusalKind
from askit_api.documents.models import Document
from askit_api.uncovered.constants import (
    LOCK_KEY_PREFIX,
    LOCK_TIMEOUT,
    RECORDED_CHANNELS,
    STATEMENT_TIMEOUT,
    THRESHOLD_REFUSAL,
    GroupStatus,
    ResolvedBy,
)
from askit_api.uncovered.helpers import GroupFields
from askit_api.uncovered.models import UncoveredGroup, UncoveredQuestion

# Stored values read back through the same validation as the code's own.
STATUS: TypeAdapter[GroupStatus] = TypeAdapter(GroupStatus)
KIND: TypeAdapter[RefusalKind] = TypeAdapter(RefusalKind)
OWNER_KIND: TypeAdapter[RefusalKind | None] = TypeAdapter(RefusalKind | None)
RESOLVED_BY: TypeAdapter[ResolvedBy | None] = TypeAdapter(ResolvedBy | None)

# The hour a question came in, in UTC whatever the session's time zone. Its
# arguments are written inline: Postgres matches a GROUP BY to the select list
# by its text, and each bound parameter would be a new one.
QUESTION_HOUR: Final = func.date_trunc(
    literal_column("'hour'"), UncoveredQuestion.asked_at, literal_column("'UTC'")
)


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


@dataclass(frozen=True)
class GroupSummary:
    """A group with its questions counted: all of them, or a period's."""

    id: UUID
    status: str
    kind: str
    # Its first question, whenever it came: it names the group.
    question: str
    question_language: str
    times: int
    last_asked_at: datetime
    channels: list[str]
    languages: list[str]
    resolved_by: str | None
    is_threshold_only: bool
    hits_since_resolved: int
    status_changed_at: datetime
    faq_document_id: UUID | None


@dataclass(frozen=True)
class Wording:
    message_id: UUID
    conversation_id: UUID
    question: str
    channel: str
    language: str
    asked_at: datetime


@dataclass(frozen=True)
class ExportedQuestion:
    """An uncovered question as the account's export shows it (plan, 8.7d),
    with its group's list and state."""

    group_id: UUID
    kind: str
    status: str
    asked_at: datetime
    channel: str
    language: str
    question: str


@dataclass(frozen=True)
class FaqDocument:
    id: UUID
    file_name: str
    status: str
    error_code: str | None
    chunk_count: int


@dataclass(frozen=True)
class HourCount:
    hour: datetime
    count: int


@dataclass(frozen=True)
class MessageGroup:
    """The group a refused message joined, as Conversations' note shows it."""

    message_id: UUID
    group_id: UUID
    kind: str
    status: str
    # All the group's questions, whenever they came.
    times: int


def _group_kind() -> ColumnElement[str]:
    """The list a group is in: the owner's choice, else the one its refusals
    gave."""
    return func.coalesce(UncoveredGroup.owner_kind, UncoveredGroup.detected_kind)


async def has_groups(session: AsyncSession, business_id: UUID) -> bool:
    """Whether the business has a group at all, in any list or status."""
    statement = select(
        select(UncoveredGroup.id).where(UncoveredGroup.business_id == business_id).exists()
    )
    return bool(await session.scalar(statement))


async def count_open_groups(session: AsyncSession, business_id: UUID) -> dict[str, int]:
    """The business's open groups in each list, whatever the period."""
    statement = (
        select(_group_kind().label("kind"), func.count().label("open_groups"))
        .where(UncoveredGroup.business_id == business_id, UncoveredGroup.status == "open")
        .group_by(_group_kind())
    )
    return {row.kind: row.open_groups for row in await session.execute(statement)}


async def list_groups(
    session: AsyncSession,
    business_id: UUID,
    *,
    kind: str,
    status: str,
    since: datetime | None,
    limit: int,
) -> list[GroupSummary]:
    """A list's groups with a question asked since `since` (any, with None),
    counted over those questions: the most asked first, then the most recently
    asked."""
    return await _summaries(
        session,
        business_id,
        since=since,
        conditions=(UncoveredGroup.status == status, _group_kind() == kind),
        limit=limit,
    )


async def find_message_groups(
    session: AsyncSession, business_id: UUID, message_ids: Sequence[UUID]
) -> list[MessageGroup]:
    """The groups these messages joined, each with its list, its status and all
    its questions counted. A message no group holds has none."""
    if not message_ids:
        return []
    asked = aliased(UncoveredQuestion)
    times = (
        select(func.count())
        .select_from(UncoveredQuestion)
        .where(
            UncoveredQuestion.business_id == business_id,
            UncoveredQuestion.group_id == UncoveredGroup.id,
        )
        .correlate(UncoveredGroup)
        .scalar_subquery()
    )
    statement = (
        select(
            asked.message_id,
            UncoveredGroup.id.label("group_id"),
            _group_kind().label("kind"),
            UncoveredGroup.status,
            times.label("times"),
        )
        .select_from(asked)
        .join(
            UncoveredGroup,
            and_(
                UncoveredGroup.business_id == asked.business_id,
                UncoveredGroup.id == asked.group_id,
            ),
        )
        .where(asked.business_id == business_id, asked.message_id.in_(message_ids))
    )
    return [
        MessageGroup(
            message_id=row.message_id,
            group_id=row.group_id,
            kind=row.kind,
            status=row.status,
            times=row.times,
        )
        for row in await session.execute(statement)
    ]


async def find_group(
    session: AsyncSession, business_id: UUID, group_id: UUID
) -> GroupSummary | None:
    """The group with all its questions counted."""
    found = await _summaries(
        session, business_id, since=None, conditions=(UncoveredGroup.id == group_id,), limit=1
    )
    return found[0] if found else None


async def _summaries(
    session: AsyncSession,
    business_id: UUID,
    *,
    since: datetime | None,
    conditions: Sequence[ColumnElement[bool]],
    limit: int,
) -> list[GroupSummary]:
    counted = [UncoveredQuestion.business_id == business_id]
    if since is not None:
        counted.append(UncoveredQuestion.asked_at >= since)
    asked = (
        select(
            UncoveredQuestion.group_id,
            func.count().label("times"),
            func.max(UncoveredQuestion.asked_at).label("last_asked_at"),
            func.array_agg(distinct(UncoveredQuestion.channel)).label("channels"),
            func.array_agg(distinct(UncoveredQuestion.language)).label("languages"),
        )
        .where(*counted)
        .group_by(UncoveredQuestion.group_id)
        .subquery("asked")
    )
    first = aliased(UncoveredQuestion)
    first_question = (
        select(Message.question, first.language)
        .join(first, and_(first.business_id == Message.business_id, first.message_id == Message.id))
        .where(first.business_id == business_id, first.group_id == UncoveredGroup.id)
        .order_by(first.asked_at, first.id)
        .limit(1)
        .lateral("first_question")
    )
    other = aliased(UncoveredQuestion)
    is_threshold_only = ~(
        select(other.id)
        .where(
            other.business_id == business_id,
            other.group_id == UncoveredGroup.id,
            other.refusal_reason != THRESHOLD_REFUSAL,
        )
        .exists()
    )
    statement = (
        select(
            UncoveredGroup.id,
            UncoveredGroup.status,
            _group_kind().label("kind"),
            first_question.c.question,
            first_question.c.language.label("question_language"),
            asked.c.times,
            asked.c.last_asked_at,
            asked.c.channels,
            asked.c.languages,
            UncoveredGroup.resolved_by,
            is_threshold_only.label("is_threshold_only"),
            UncoveredGroup.hits_since_resolved,
            UncoveredGroup.status_changed_at,
            UncoveredGroup.faq_document_id,
        )
        .select_from(UncoveredGroup)
        .join(asked, asked.c.group_id == UncoveredGroup.id)
        .join(first_question, true())
        .where(UncoveredGroup.business_id == business_id, *conditions)
        # The id breaks ties, so the order never changes between two reads.
        .order_by(asked.c.times.desc(), asked.c.last_asked_at.desc(), UncoveredGroup.id)
        .limit(limit)
    )
    return [
        GroupSummary(
            id=row.id,
            status=row.status,
            kind=row.kind,
            question=row.question,
            question_language=row.question_language,
            times=row.times,
            last_asked_at=row.last_asked_at,
            channels=list(row.channels),
            languages=list(row.languages),
            resolved_by=row.resolved_by,
            is_threshold_only=row.is_threshold_only,
            hits_since_resolved=row.hits_since_resolved,
            status_changed_at=row.status_changed_at,
            faq_document_id=row.faq_document_id,
        )
        for row in await session.execute(statement)
    ]


async def list_all_questions(session: AsyncSession, business_id: UUID) -> list[ExportedQuestion]:
    """Every uncovered question of the business as it was asked, group by
    group in the order they started, for an export."""
    statement = (
        select(
            UncoveredQuestion.group_id,
            _group_kind().label("kind"),
            UncoveredGroup.status,
            UncoveredQuestion.asked_at,
            UncoveredQuestion.channel,
            UncoveredQuestion.language,
            Message.question,
        )
        .select_from(UncoveredQuestion)
        .join(
            UncoveredGroup,
            and_(
                UncoveredGroup.business_id == UncoveredQuestion.business_id,
                UncoveredGroup.id == UncoveredQuestion.group_id,
            ),
        )
        .join(
            Message,
            and_(
                Message.business_id == UncoveredQuestion.business_id,
                Message.id == UncoveredQuestion.message_id,
            ),
        )
        .where(UncoveredQuestion.business_id == business_id)
        .order_by(UncoveredGroup.created_at, UncoveredGroup.id, UncoveredQuestion.asked_at)
    )
    return [
        ExportedQuestion(
            group_id=row.group_id,
            kind=row.kind,
            status=row.status,
            asked_at=row.asked_at,
            channel=row.channel,
            language=row.language,
            question=row.question,
        )
        for row in await session.execute(statement)
    ]


async def list_wordings(
    session: AsyncSession, business_id: UUID, group_id: UUID, *, limit: int
) -> list[Wording]:
    """The group's questions as they were asked, the most recent first."""
    statement = (
        select(
            UncoveredQuestion.message_id,
            Message.conversation_id,
            Message.question,
            UncoveredQuestion.channel,
            UncoveredQuestion.language,
            UncoveredQuestion.asked_at,
        )
        .select_from(UncoveredQuestion)
        .join(
            Message,
            and_(
                Message.business_id == UncoveredQuestion.business_id,
                Message.id == UncoveredQuestion.message_id,
            ),
        )
        .where(UncoveredQuestion.business_id == business_id, UncoveredQuestion.group_id == group_id)
        .order_by(UncoveredQuestion.asked_at.desc(), UncoveredQuestion.id.desc())
        .limit(limit)
    )
    return [
        Wording(
            message_id=row.message_id,
            conversation_id=row.conversation_id,
            question=row.question,
            channel=row.channel,
            language=row.language,
            asked_at=row.asked_at,
        )
        for row in await session.execute(statement)
    ]


async def find_faq(
    session: AsyncSession, business_id: UUID, document_id: UUID
) -> FaqDocument | None:
    """The FAQ a group was answered with, as Documents shows it."""
    statement = select(
        Document.id, Document.file_name, Document.status, Document.error_code, Document.chunk_count
    ).where(Document.business_id == business_id, Document.id == document_id)
    row = (await session.execute(statement)).one_or_none()
    if row is None:
        return None
    return FaqDocument(
        id=row.id,
        file_name=row.file_name,
        status=row.status,
        error_code=row.error_code,
        chunk_count=row.chunk_count,
    )


async def count_questions_by_hour(
    session: AsyncSession, business_id: UUID, *, kind: str, since: datetime
) -> list[HourCount]:
    """A list's questions asked since `since`, per hour, oldest first: every
    status counts. Hours with none are left out."""
    statement = (
        select(QUESTION_HOUR.label("hour"), func.count().label("questions"))
        .select_from(UncoveredQuestion)
        .join(
            UncoveredGroup,
            and_(
                UncoveredGroup.business_id == UncoveredQuestion.business_id,
                UncoveredGroup.id == UncoveredQuestion.group_id,
            ),
        )
        .where(
            UncoveredQuestion.business_id == business_id,
            UncoveredQuestion.asked_at >= since,
            _group_kind() == kind,
        )
        .group_by(QUESTION_HOUR)
        .order_by(QUESTION_HOUR)
    )
    return [
        HourCount(hour=row.hour, count=row.questions) for row in await session.execute(statement)
    ]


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


async def find_group_fields(
    session: AsyncSession, business_id: UUID, group_id: UUID
) -> GroupFields | None:
    """What the owner and later answers change in the group, its row locked
    until the transaction ends: deleting its FAQ in Documents waits for it."""
    statement = (
        select(
            UncoveredGroup.status,
            UncoveredGroup.owner_kind,
            UncoveredGroup.resolved_by,
            UncoveredGroup.faq_document_id,
            UncoveredGroup.hits_since_resolved,
        )
        .where(UncoveredGroup.business_id == business_id, UncoveredGroup.id == group_id)
        .with_for_update()
    )
    row = (await session.execute(statement)).one_or_none()
    if row is None:
        return None
    return GroupFields(
        status=STATUS.validate_python(row.status),
        owner_kind=OWNER_KIND.validate_python(row.owner_kind),
        resolved_by=RESOLVED_BY.validate_python(row.resolved_by),
        faq_document_id=row.faq_document_id,
        hits_since_resolved=row.hits_since_resolved,
    )


async def update_group_fields(
    session: AsyncSession,
    business_id: UUID,
    group_id: UUID,
    *,
    before: GroupFields,
    after: GroupFields,
) -> None:
    """Writes only the fields that changed, and the time of a new status."""
    values: dict[str, object] = {
        name: value for name, value in asdict(after).items() if getattr(before, name) != value
    }
    if not values:
        return
    if after.status != before.status:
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
