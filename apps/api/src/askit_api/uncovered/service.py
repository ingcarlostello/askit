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
from askit_api.uncovered import repository
from askit_api.uncovered.constants import (
    GROUPING_CUT,
    LIST_MAX_GROUPS,
    RECORDED_CHANNELS,
    WORDINGS_MAX,
    GroupStatus,
)
from askit_api.uncovered.exceptions import InvalidPeriodError, UncoveredGroupNotFoundError
from askit_api.uncovered.helpers import GroupState, after_joining, is_asked_again, is_period_start
from askit_api.uncovered.repository import GroupSummary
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


class UncoveredRecorder:
    """Records the questions a business's assistant refuses on its link and its
    widget, and a demo business's in the demo; never Test my bot's (plan, 8.5).
    The session must be bound to the business (ADR 0001)."""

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
        its own: if it fails or waits too long, the question is only left out,
        and the reply and the count stay as they were. Never raises."""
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
        try:
            group_id, is_new = await self.record_refusal(business_id, refusal)
        except Exception as error:
            # Whatever went wrong, the visitor already has their reply (8.5a2).
            logger.warning("uncovered_record_failed reason=%s", type(error).__name__)
            # A timeout can leave the connection mid-cancel: dropped, not reused.
            await self._session.invalidate()
            return
        logger.info(
            "uncovered_recorded message_id=%s group_id=%s new_group=%s",
            message_id,
            group_id,
            is_new,
        )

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
    to the business (ADR 0001)."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list(
        self,
        business_id: UUID,
        *,
        kind: RefusalKind,
        status: GroupStatus,
        since: datetime,
        now: datetime,
    ) -> GroupListOut:
        """The tabs' open counts, and a list's groups asked in the period that
        starts at `since`. Raises InvalidPeriodError."""
        _check_period(since, now)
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
