import asyncio
import logging
from dataclasses import asdict
from datetime import datetime
from typing import Final
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.chat.answering import AnswerService, AnswerWithoutDocuments, DocumentsAnswer
from askit_api.chat.schemas import (
    CallUsageOut,
    TestAnswerOut,
    TestQuestionRequest,
    WithoutDocumentsOut,
)
from askit_api.conversations.constants import TEST_CHANNEL
from askit_api.conversations.helpers import refusal_kind
from askit_api.conversations.repository import AnswerUsage, NewMessage
from askit_api.conversations.service import ConversationsService, RecordedMessage
from askit_api.limits import repository as limits
from askit_api.limits.constants import ANSWER_TIME_CAP_SECONDS
from askit_api.limits.exceptions import TestLimitReachedError
from askit_api.limits.helpers import next_utc_midnight, questions_left, utc_day
from askit_api.limits.schemas import DailyQuotaOut

logger = logging.getLogger(__name__)

# What a conversation keeps of each cited passage (conversations.schemas.CitationOut).
CITATION_FIELDS: Final = {"chunk_id", "document_id", "source_name", "location", "content", "quote"}


class TestChatService:
    """Answers the owner's questions in Test my bot (plan, Phase 5) and keeps
    them in its conversations, up to `questions_per_day` a day per business
    (plan, 10.3). The session behind the services must be bound to the
    business (ADR 0001)."""

    def __init__(
        self,
        session: AsyncSession,
        answers: AnswerService,
        conversations: ConversationsService,
        *,
        questions_per_day: int,
    ) -> None:
        self._session = session
        self._answers = answers
        self._conversations = conversations
        self._questions_per_day = questions_per_day

    async def quota(self, business_id: UUID, now: datetime) -> DailyQuotaOut:
        used = await limits.count_test_questions(self._session, business_id, utc_day(now))
        return self._quota(used, now)

    async def has_asked(self, business_id: UUID) -> bool:
        """Whether the owner ever tried Test my bot (Overview's checklist)."""
        return await limits.has_test_questions(self._session, business_id)

    async def answer(
        self, business_id: UUID, request: TestQuestionRequest, now: datetime
    ) -> TestAnswerOut:
        """Before the model, the day's limit (rules, 17): every question
        counts, refusals included, and a side-by-side one counts once. Raises
        ConversationNotFoundError for a conversation that isn't one of the
        business's test chats, TestLimitReachedError, and EmbeddingError or
        LlmError if a provider fails. Any failure once the question is counted
        (a provider, the time cap, the database) gives it back before it's
        raised."""
        if request.conversation_id is not None:
            await self._conversations.check_conversation(
                business_id, request.conversation_id, TEST_CHANNEL
            )
        day = utc_day(now)
        used = await limits.reserve_test_question(
            self._session, business_id, day, self._questions_per_day
        )
        if used is None:
            logger.info("test_limit_reached business_id=%s", business_id)
            raise TestLimitReachedError(self._questions_per_day, next_utc_midnight(now), now)
        # Committed before the answer, so a question asked at the same time
        # already counts this one.
        await self._session.commit()
        try:
            async with asyncio.timeout(ANSWER_TIME_CAP_SECONDS):
                answer, without_documents = await self._answer(business_id, request)
            recorded = await self._conversations.record_message(
                business_id,
                request.conversation_id,
                new_message(request.question, answer, without_documents),
                TEST_CHANNEL,
            )
        except Exception:
            # The time cap can cancel a query midway and leave its connection
            # unusable, so even a rollback fails there: the connection is
            # dropped, and the question goes back on a fresh one, still bound
            # to the business.
            await self._session.invalidate()
            await limits.give_back_test_question(self._session, business_id, day)
            await self._session.commit()
            raise
        return self._answer_out(recorded, answer, without_documents, self._quota(used, now))

    async def _answer(
        self, business_id: UUID, request: TestQuestionRequest
    ) -> tuple[DocumentsAnswer, AnswerWithoutDocuments | None]:
        if request.mode != "side_by_side":
            return await self._answers.answer(business_id, request.question, request.locale), None
        # The answer without documents needs no search, so it runs beside the
        # real one. Only the real one uses the database, and in this task: the
        # time cap stops it here, never while another task still holds the
        # session the question is given back on.
        without_documents = asyncio.create_task(
            self._answers.answer_without_documents(request.question)
        )
        try:
            answer = await self._answers.answer(business_id, request.question, request.locale)
        except BaseException:
            without_documents.cancel()
            raise
        return answer, await without_documents

    def _quota(self, used: int, now: datetime) -> DailyQuotaOut:
        return DailyQuotaOut(
            questions_per_day=self._questions_per_day,
            questions_left=questions_left(used, self._questions_per_day),
            resets_at=next_utc_midnight(now),
        )

    def _answer_out(
        self,
        recorded: RecordedMessage,
        answer: DocumentsAnswer,
        without_documents: AnswerWithoutDocuments | None,
        quota: DailyQuotaOut,
    ) -> TestAnswerOut:
        timings = answer.timings
        logger.info(
            "answer_timings message_id=%s embedding_ms=%s search_ms=%s model_ms=%s total_ms=%s",
            recorded.message_id,
            timings.embedding_ms,
            timings.search_ms,
            timings.model_ms,
            timings.total_ms,
        )
        return TestAnswerOut(
            conversation_id=recorded.conversation_id,
            message_id=recorded.message_id,
            answerable=answer.answerable,
            refusal_kind=refusal_kind(answer.refusal_reason),
            answer=answer.answer,
            language=answer.language,
            passages=answer.passages,
            usage=usage_out(answer.usage),
            without_documents=None
            if without_documents is None
            else WithoutDocumentsOut(
                answer=without_documents.answer, usage=usage_out(without_documents.usage)
            ),
            quota=quota,
        )


def usage_out(usage: AnswerUsage) -> CallUsageOut:
    return CallUsageOut(
        model=usage.model,
        input_tokens=usage.input_tokens,
        cached_input_tokens=usage.cached_input_tokens,
        output_tokens=usage.output_tokens,
        cost_micro_usd=usage.cost_micro_usd,
        latency_ms=usage.latency_ms,
    )


def new_message(
    question: str, answer: DocumentsAnswer, without_documents: AnswerWithoutDocuments | None
) -> NewMessage:
    """The stored question: its answer, the cited passages as they were and the
    usage record (rules, 17). No visitor data (plan, 6.1)."""
    return NewMessage(
        question=question,
        answerable=answer.answerable,
        answer=answer.answer,
        language=answer.language,
        refusal_reason=answer.refusal_reason,
        citations=[
            passage.model_dump(mode="json", include=CITATION_FIELDS)
            for passage in answer.passages
            if passage.cited
        ],
        usage=answer.usage,
        without_documents=None
        if without_documents is None
        else {"answer": without_documents.answer, **asdict(without_documents.usage)},
    )
