import logging
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.chat.answering import DocumentsAnswer
from askit_api.conversations.constants import ConversationChannel
from askit_api.conversations.helpers import refusal_kind
from askit_api.conversations.schemas import RefusalKind
from askit_api.documents.models import Document
from askit_api.documents.service import DocumentsService
from askit_api.uncovered import repository
from askit_api.uncovered.constants import (
    GROUPING_CUT,
    HIT_CHANNELS,
    LIST_MAX_GROUPS,
    RECORDED_CHANNELS,
    WORDINGS_MAX,
    GroupStatus,
    OwnerAction,
)
from askit_api.uncovered.exceptions import (
    InvalidPeriodError,
    UncoveredGroupChangedError,
    UncoveredGroupNotFoundError,
)
from askit_api.uncovered.helpers import (
    GroupFields,
    GroupState,
    after_answered,
    after_faq,
    after_joining,
    after_owner_action,
    faq_text,
    faq_title,
    is_asked_again,
    is_period_start,
)
from askit_api.uncovered.repository import ExportedQuestion, GroupSummary
from askit_api.uncovered.schemas import (
    FaqOut,
    GroupListOut,
    GroupOut,
    GroupSummaryOut,
    HourCountOut,
    HourCountsOut,
    OpenCountsOut,
    WordingOut,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Refusal:
    """A refused question to record: its message, its vector, and where and why
    it was refused."""

    message_id: UUID
    embedding: Sequence[float]
    embedding_model: str
    kind: RefusalKind
    # The stored reason (chat.helpers.RefusalReason).
    reason: str
    language: str
    channel: str


@dataclass(frozen=True)
class AnsweredGroup:
    group: GroupOut
    # The FAQ "Answer it" saved, for the caller to queue its processing.
    faq_document_id: UUID


class UncoveredRecorder:
    """Records the questions a business's assistant refuses on its link and its
    widget, and a demo business's in the demo; never Test my bot's (plan, 8.5).
    Answers with a source on the link and the widget resolve the group they're
    near, or add it a hit (8.5b2). The session must be bound to the business
    (ADR 0001)."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def record(
        self,
        business_id: UUID,
        message_id: UUID,
        answer: DocumentsAnswer,
        channel: ConversationChannel,
    ) -> None:
        """Once the reply is stored and counted, best effort, in a transaction of
        its own: if it fails or waits too long, nothing changes, and the reply
        and the count stay as they were. Never raises."""
        try:
            if answer.answerable:
                await self._record_answer(business_id, message_id, answer, channel)
            else:
                await self._record_refusal(business_id, message_id, answer, channel)
        except Exception as error:
            # Whatever went wrong, the visitor already has their reply (8.5a2).
            logger.warning("uncovered_record_failed reason=%s", type(error).__name__)
            # A timeout can leave the connection mid-cancel: dropped, not reused.
            await self._session.invalidate()

    async def _record_refusal(
        self,
        business_id: UUID,
        message_id: UUID,
        answer: DocumentsAnswer,
        channel: ConversationChannel,
    ) -> None:
        reason = answer.refusal_reason
        kind = refusal_kind(reason)
        if reason is None or kind is None or channel not in RECORDED_CHANNELS:
            return
        refusal = Refusal(
            message_id=message_id,
            embedding=answer.question_embedding,
            embedding_model=answer.embedding_model,
            kind=kind,
            reason=reason,
            language=answer.language,
            channel=channel,
        )
        group_id, is_new = await self.record_refusal(business_id, refusal)
        logger.info(
            "uncovered_recorded message_id=%s group_id=%s new_group=%s",
            message_id,
            group_id,
            is_new,
        )

    async def _record_answer(
        self,
        business_id: UUID,
        message_id: UUID,
        answer: DocumentsAnswer,
        channel: ConversationChannel,
    ) -> None:
        if channel not in HIT_CHANNELS:
            return
        group_id = await self.record_answer(
            business_id, answer.question_embedding, embedding_model=answer.embedding_model
        )
        if group_id is not None:
            logger.info("uncovered_answered message_id=%s group_id=%s", message_id, group_id)

    async def record_answer(
        self, business_id: UUID, embedding: Sequence[float], *, embedding_model: str
    ) -> UUID | None:
        """A later answer with a source, and commits: the open group it's near
        is resolved, a resolved one gets a hit. The group it changed, if any."""
        session = self._session
        await repository.limit_waits(session)
        await repository.lock_business(session, business_id)
        nearest = await repository.find_nearest_group(
            session, business_id, embedding, embedding_model=embedding_model
        )
        changed: UUID | None = None
        if nearest is not None and nearest.similarity >= GROUPING_CUT:
            before = await repository.find_group_fields(session, business_id, nearest.id)
            after = after_answered(before) if before is not None else None
            if before is not None and after is not None:
                await repository.update_group_fields(
                    session, business_id, nearest.id, before=before, after=after
                )
                changed = nearest.id
        await session.commit()
        return changed

    async def record_refusal(self, business_id: UUID, refusal: Refusal) -> tuple[UUID, bool]:
        """Records one refusal and commits: the question's group, and whether
        it's new. Raises whatever fails; the chat's path and the backfill
        (8.5a3) each decide what a failure means."""
        session = self._session
        await repository.limit_waits(session)
        await repository.lock_business(session, business_id)
        nearest = await repository.find_nearest_group(
            session, business_id, refusal.embedding, embedding_model=refusal.embedding_model
        )
        if nearest is not None and nearest.similarity >= GROUPING_CUT:
            group_id, is_new = nearest.id, False
            before = GroupState(status=nearest.status, detected_kind=nearest.detected_kind)
            after = after_joining(before, refusal.kind)
            if after != before:
                await repository.update_group(
                    session,
                    business_id,
                    group_id,
                    status=after.status,
                    detected_kind=after.detected_kind,
                    is_status_changed=after.status != before.status,
                )
        else:
            is_new = True
            group_id = await repository.add_group(
                session,
                business_id,
                embedding=refusal.embedding,
                embedding_model=refusal.embedding_model,
                kind=refusal.kind,
            )
        await repository.add_question(
            session,
            business_id,
            group_id,
            message_id=refusal.message_id,
            channel=refusal.channel,
            language=refusal.language,
            refusal_reason=refusal.reason,
        )
        await session.commit()
        return group_id, is_new


class UncoveredService:
    """The owner's uncovered questions (plan, 8.5b). The session must be bound
    to the business (ADR 0001), and `documents` must share it: "Answer it"
    commits the FAQ and the group together."""

    def __init__(self, session: AsyncSession, documents: DocumentsService) -> None:
        self._session = session
        self._documents = documents

    async def answer(
        self, business_id: UUID, group_id: UUID, *, question: str, answer: str
    ) -> AnsweredGroup:
        """Saves the answer as an FAQ of the business's documents and resolves
        the group with it, in one commit (plan, 8.5b2); the caller queues the
        FAQ's processing. Only an open group is answered. Raises
        UncoveredGroupNotFoundError, UncoveredGroupChangedError and
        StorageLimitReachedError."""
        # The recorder's lock: a refusal can't reopen the group meanwhile.
        await repository.lock_business(self._session, business_id)
        before = await self._fields(business_id, group_id)
        if before.status != "open":
            raise UncoveredGroupChangedError()

        async def resolve(faq: Document) -> None:
            await repository.update_group_fields(
                self._session,
                business_id,
                group_id,
                before=before,
                after=after_faq(before, faq.id),
            )

        faq = await self._documents.paste(
            business_id, faq_title(question), faq_text(question, answer), before_commit=resolve
        )
        return AnsweredGroup(group=await self.get(business_id, group_id), faq_document_id=faq.id)

    async def change_state(
        self,
        business_id: UUID,
        group_id: UUID,
        *,
        action: OwnerAction,
        kind: RefusalKind | None = None,
    ) -> GroupOut:
        """Dismisses, restores, marks as covered, reopens or moves the group
        (`kind`, the list it goes to). Raises UncoveredGroupNotFoundError and
        UncoveredGroupChangedError."""
        await repository.lock_business(self._session, business_id)
        before = await self._fields(business_id, group_id)
        after = after_owner_action(before, action, kind)
        if after is None:
            raise UncoveredGroupChangedError()
        await repository.update_group_fields(
            self._session, business_id, group_id, before=before, after=after
        )
        await self._session.commit()
        return await self.get(business_id, group_id)

    async def _fields(self, business_id: UUID, group_id: UUID) -> GroupFields:
        fields = await repository.find_group_fields(self._session, business_id, group_id)
        if fields is None:
            raise UncoveredGroupNotFoundError()
        return fields

    # Before `list`, which hides the built-in in the class's annotations.
    async def most_asked_open(self, business_id: UUID, *, limit: int) -> list[GroupSummaryOut]:
        """The open groups of "Not in your documents", the most asked first,
        with all their questions counted: Overview's "Not covered yet" (plan,
        8.6)."""
        summaries = await repository.list_groups(
            self._session,
            business_id,
            kind="not_documented",
            status="open",
            since=None,
            limit=limit,
        )
        return [GroupSummaryOut.model_validate(_summary_fields(summary)) for summary in summaries]

    async def all_questions(self, business_id: UUID) -> list[ExportedQuestion]:
        """Every uncovered question with its group, for the account's export
        (plan, 8.7d)."""
        return await repository.list_all_questions(self._session, business_id)

    async def list(
        self,
        business_id: UUID,
        *,
        kind: RefusalKind,
        status: GroupStatus,
        since: datetime,
        now: datetime,
    ) -> GroupListOut:
        """Whether the business has any group, the tabs' open counts, and a
        list's groups asked in the period that starts at `since`. Raises
        InvalidPeriodError."""
        _check_period(since, now)
        has_groups = await repository.has_groups(self._session, business_id)
        counts = await repository.count_open_groups(self._session, business_id)
        summaries = await repository.list_groups(
            self._session,
            business_id,
            kind=kind,
            status=status,
            since=since,
            # One more than the list holds tells whether more matched.
            limit=LIST_MAX_GROUPS + 1,
        )
        return GroupListOut(
            has_groups=has_groups,
            open_counts=OpenCountsOut(
                not_documented=counts.get("not_documented", 0),
                off_topic=counts.get("off_topic", 0),
            ),
            groups=[
                GroupSummaryOut.model_validate(_summary_fields(summary))
                for summary in summaries[:LIST_MAX_GROUPS]
            ],
            has_more=len(summaries) > LIST_MAX_GROUPS,
        )

    async def hours(
        self, business_id: UUID, *, kind: RefusalKind, since: datetime, now: datetime
    ) -> HourCountsOut:
        """A list's questions per hour since `since`, for the map. Raises
        InvalidPeriodError."""
        _check_period(since, now)
        counts = await repository.count_questions_by_hour(
            self._session, business_id, kind=kind, since=since
        )
        return HourCountsOut(
            hours=[HourCountOut(hour=count.hour, count=count.count) for count in counts]
        )

    async def get(self, business_id: UUID, group_id: UUID) -> GroupOut:
        """The whole group, with its most recent wordings and its FAQ. Raises
        UncoveredGroupNotFoundError."""
        group = await repository.find_group(self._session, business_id, group_id)
        if group is None:
            raise UncoveredGroupNotFoundError()
        wordings = await repository.list_wordings(
            self._session, business_id, group_id, limit=WORDINGS_MAX
        )
        faq = (
            await repository.find_faq(self._session, business_id, group.faq_document_id)
            if group.faq_document_id is not None
            else None
        )
        # Ends the read: an FAQ may be processed after the response, and no
        # connection should wait meanwhile.
        await self._session.commit()
        return GroupOut.model_validate(
            _summary_fields(group)
            | {
                "kind": group.kind,
                "status": group.status,
                "faq": (
                    FaqOut.model_validate(faq, from_attributes=True) if faq is not None else None
                ),
                "wordings": [
                    WordingOut.model_validate(wording, from_attributes=True) for wording in wordings
                ],
            }
        )


def _check_period(since: datetime, now: datetime) -> None:
    if not is_period_start(since, now):
        raise InvalidPeriodError()


def _summary_fields(summary: GroupSummary) -> dict[str, object]:
    """A group's fields as a row shows them, validated by the response schema
    like any stored value read back."""
    return {
        "id": summary.id,
        "question": summary.question,
        "question_language": summary.question_language,
        "times": summary.times,
        "last_asked_at": summary.last_asked_at,
        "channels": sorted(summary.channels),
        "languages": sorted(summary.languages),
        "resolved_by": summary.resolved_by,
        "is_asked_again": is_asked_again(summary.status, summary.resolved_by),
        "is_threshold_only": summary.is_threshold_only,
        "hits_since_resolved": summary.hits_since_resolved,
        "status_changed_at": summary.status_changed_at,
    }
