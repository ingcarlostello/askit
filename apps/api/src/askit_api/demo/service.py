import asyncio
import logging
import math
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses.service import BusinessService
from askit_api.chat.answering import AnswerService, DocumentsAnswer
from askit_api.chat.service import new_message
from askit_api.conversations.constants import DEMO_CHANNEL
from askit_api.conversations.helpers import refusal_kind
from askit_api.conversations.service import ConversationsService
from askit_api.core.db import bind_business
from askit_api.core.errors import RateLimitedError
from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.demo import repository
from askit_api.demo.constants import UNKNOWN_CLIENT, VISITOR_PASSAGE_FIELDS
from askit_api.demo.exceptions import DemoBusinessNotFoundError, DemoLimitReachedError
from askit_api.demo.models import DemoQuestionCount
from askit_api.demo.schemas import (
    DemoAnswerOut,
    DemoBusinessOut,
    DemoOut,
    DemoPassageOut,
    DemoQuestionRequest,
)
from askit_api.limits.constants import ANSWER_TIME_CAP_SECONDS
from askit_api.limits.exceptions import SpamBlockedError
from askit_api.limits.helpers import next_utc_midnight, questions_left, utc_day
from askit_api.limits.schemas import DailyQuotaOut
from askit_api.limits.spam import SpamGuard, SpamMessage
from askit_api.uncovered.service import UncoveredRecorder

logger = logging.getLogger(__name__)


async def daily_counts(session: AsyncSession, user_id: str) -> list[DemoQuestionCount]:
    """The account's questions to the demo, day by day, for its export (plan,
    8.7d). They're the account's, not a business's (rules, 16)."""
    return await repository.list_counts(session, user_id)


class DemoService:
    """The public demo (plan, Phase 7): anyone signed in asks a demo business,
    up to `questions_per_day` questions a day per account. A demo business is
    public because of its mark, so nobody's ownership is checked (rules, 8)."""

    def __init__(
        self,
        session: AsyncSession,
        answers: AnswerService,
        conversations: ConversationsService,
        *,
        uncovered: UncoveredRecorder,
        rate_limiter: SlidingWindowRateLimiter,
        spam_guard: SpamGuard,
        questions_per_day: int,
    ) -> None:
        self._session = session
        self._answers = answers
        self._conversations = conversations
        self._uncovered = uncovered
        self._rate_limiter = rate_limiter
        self._spam_guard = spam_guard
        self._questions_per_day = questions_per_day

    async def overview(self, user_id: str, now: datetime) -> DemoOut:
        businesses = await BusinessService(self._session).list_demo()
        used = await repository.count_questions(self._session, user_id, utc_day(now))
        return DemoOut(
            businesses=[
                DemoBusinessOut(slug=business.demo_slug)
                for business in businesses
                if business.demo_slug is not None
            ],
            quota=self._quota(used, now),
        )

    async def ask(
        self, user_id: str, client_ip: str | None, request: DemoQuestionRequest, now: datetime
    ) -> DemoAnswerOut:
        """Before the model, in the order of rules 17 and of the visitors' path
        (plan, Phase 8): the business, the spam guard, the per-IP backup, then
        the account's daily limit; the answer then applies the similarity
        threshold. Raises DemoBusinessNotFoundError, SpamBlockedError,
        RateLimitedError, ConversationNotFoundError and DemoLimitReachedError.
        Any other failure once the question is counted (a provider, the time
        cap, the database) gives the question back, to the day's count and to
        the spam guard, before it's raised."""
        business = await BusinessService(self._session).find_demo(request.business)
        if business is None:
            raise DemoBusinessNotFoundError()
        # The demo's visitor is the account, with its IP (plan, 10.3).
        message = SpamMessage(
            scope=str(business.id), visitor=user_id, ip=client_ip, question=request.question
        )
        self._check_spam(message, now)
        decision = self._rate_limiter.hit(client_ip or UNKNOWN_CLIENT, now)
        if not decision.is_allowed:
            raise RateLimitedError(math.ceil(decision.retry_after.total_seconds()))
        await bind_business(self._session, business.id)
        if request.conversation_id is not None:
            await self._conversations.check_conversation(
                business.id, request.conversation_id, DEMO_CHANNEL
            )

        day = utc_day(now)
        used = await repository.reserve_question(
            self._session, user_id, day, self._questions_per_day
        )
        if used is None:
            logger.info("demo_limit_reached")
            raise DemoLimitReachedError(self._questions_per_day, next_utc_midnight(now), now)
        # Committed before the answer, so a question asked at the same time
        # already counts this one.
        await self._session.commit()

        try:
            async with asyncio.timeout(ANSWER_TIME_CAP_SECONDS):
                answer = await self._answers.answer(business.id, request.question, request.locale)
            recorded = await self._conversations.record_message(
                business.id,
                request.conversation_id,
                new_message(request.question, answer, None),
                DEMO_CHANNEL,
            )
        except Exception:
            # A failure on Askit's side gives the question back (plan, 7e). The
            # time cap can cancel a query midway and leave its connection
            # unusable, so even a rollback fails there: the connection is
            # dropped, and the question goes back on a fresh one.
            self._spam_guard.give_back(message, now)
            await self._session.invalidate()
            await repository.give_back_question(self._session, user_id, day)
            await self._session.commit()
            raise
        # Outside the give-back: the reply is stored and counted by now. Demo
        # refusals feed the demo business's lists (plan, 8.5).
        await self._uncovered.record(business.id, recorded.message_id, answer, DEMO_CHANNEL)
        _log_timings(recorded.message_id, answer)
        return DemoAnswerOut(
            conversation_id=recorded.conversation_id,
            answerable=answer.answerable,
            refusal_kind=refusal_kind(answer.refusal_reason),
            answer=answer.answer,
            language=answer.language,
            passages=[
                DemoPassageOut.model_validate(passage.model_dump(include=VISITOR_PASSAGE_FIELDS))
                for passage in answer.passages
            ],
            quota=self._quota(used, now),
        )

    def _check_spam(self, message: SpamMessage, now: datetime) -> None:
        block = self._spam_guard.check(message, now)
        if block is None:
            return
        if block.rule is not None:
            # Which rule, to tune the thresholds (plan, 10.3); never who or what.
            logger.info("spam_blocked rule=%s", block.rule)
        raise SpamBlockedError(block.until, now)

    def _quota(self, used: int, now: datetime) -> DailyQuotaOut:
        return DailyQuotaOut(
            questions_per_day=self._questions_per_day,
            questions_left=questions_left(used, self._questions_per_day),
            resets_at=next_utc_midnight(now),
        )


def _log_timings(message_id: object, answer: DocumentsAnswer) -> None:
    timings = answer.timings
    logger.info(
        "demo_answer_timings message_id=%s embedding_ms=%s search_ms=%s model_ms=%s total_ms=%s",
        message_id,
        timings.embedding_ms,
        timings.search_ms,
        timings.model_ms,
        timings.total_ms,
    )
