import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.chat.answering import DocumentsAnswer
from askit_api.conversations.constants import ConversationChannel
from askit_api.conversations.helpers import refusal_kind
from askit_api.conversations.schemas import RefusalKind
from askit_api.uncovered import repository
from askit_api.uncovered.constants import GROUPING_CUT, RECORDED_CHANNELS
from askit_api.uncovered.helpers import GroupState, after_joining

logger = logging.getLogger(__name__)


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
        try:
            group_id, is_new = await self._record(
                business_id, message_id, answer, channel, (kind, reason)
            )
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

    async def _record(
        self,
        business_id: UUID,
        message_id: UUID,
        answer: DocumentsAnswer,
        channel: str,
        refusal: tuple[RefusalKind, str],
    ) -> tuple[UUID, bool]:
        """The question's group, and whether it's new. `refusal` is the refusal's
        kind and its stored reason."""
        kind, reason = refusal
        session = self._session
        await repository.limit_waits(session)
        await repository.lock_business(session, business_id)
        nearest = await repository.find_nearest_group(
            session, business_id, answer.question_embedding, embedding_model=answer.embedding_model
        )
        if nearest is not None and nearest.similarity >= GROUPING_CUT:
            group_id, is_new = nearest.id, False
            before = GroupState(status=nearest.status, detected_kind=nearest.detected_kind)
            after = after_joining(before, kind)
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
                embedding=answer.question_embedding,
                embedding_model=answer.embedding_model,
                kind=kind,
            )
        await repository.add_question(
            session,
            business_id,
            group_id,
            message_id=message_id,
            channel=channel,
            language=answer.language,
            refusal_reason=reason,
        )
        await session.commit()
        return group_id, is_new
