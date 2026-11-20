"""The visitors' path (plan, 8.2 and 8.3; ADR 0008): a customer channel's page
and its questions, which only askit.site's server asks for. Each channel brings
its spec (visitor.channel_specs); the order of the checks is the same for all."""

import asyncio
import logging
import math
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant.schemas import AssistantOut
from askit_api.assistant.service import AssistantService
from askit_api.businesses.models import Business
from askit_api.businesses.service import BusinessService
from askit_api.chat.answering import AnswerService
from askit_api.chat.service import new_message
from askit_api.conversations.helpers import refusal_kind
from askit_api.conversations.service import ConversationsService
from askit_api.core.db import bind_business
from askit_api.core.errors import RateLimitedError
from askit_api.core.i18n import Locale
from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.demo.constants import UNKNOWN_CLIENT, VISITOR_PASSAGE_FIELDS
from askit_api.demo.schemas import DemoPassageOut
from askit_api.limits import repository as limits_repository
from askit_api.limits.constants import ANSWER_TIME_CAP_SECONDS
from askit_api.limits.exceptions import SpamBlockedError
from askit_api.limits.helpers import utc_month
from askit_api.limits.spam import SpamGuard, SpamMessage
from askit_api.suggestions.service import SuggestionsService
from askit_api.visitor.channel_specs import ChannelSpec
from askit_api.visitor.exceptions import ChatNotAvailableError
from askit_api.visitor.schemas import LinkAnswerOut, LinkOut, LinkQuestionRequest
from askit_api.visitor.tokens import (
    VisitorToken,
    new_visitor_id,
    read_visitor_token,
    sign_visitor_token,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class VisitorRules:
    """What the API's settings say about the customer channels."""

    monthly_limit: int
    # Until 8.4 brings subscriptions, only these accounts' channels answer.
    owner_ids: frozenset[str]
    token_secret: bytes


class VisitorService:
    """One customer channel's visitors, by the spec it's built with. Each
    method takes the business as the visitor named it: the link's address,
    or the widget's key."""

    def __init__(
        self,
        session: AsyncSession,
        answers: AnswerService,
        conversations: ConversationsService,
        *,
        spec: ChannelSpec,
        assistant: AssistantService,
        suggestions: SuggestionsService,
        spam_guard: SpamGuard,
        rate_limiter: SlidingWindowRateLimiter,
        rules: VisitorRules,
    ) -> None:
        self._session = session
        self._answers = answers
        self._conversations = conversations
        self._spec = spec
        self._assistant = assistant
        self._suggestions = suggestions
        self._spam_guard = spam_guard
        self._rate_limiter = rate_limiter
        self._rules = rules

    async def page(self, public_id: str, locale: Locale, now: datetime) -> LinkOut:
        """Raises the spec's not-found error and ChatNotAvailableError, the
        second one also when the month's questions are used."""
        business = await self._spec.find(BusinessService(self._session), public_id)
        if business is None:
            raise self._spec.not_found()
        await bind_business(self._session, business.id)
        name = await self._open_name(business)
        month = utc_month(now)
        used = await limits_repository.count_monthly_questions(self._session, business.id, month)
        if used >= self._rules.monthly_limit:
            raise ChatNotAvailableError()
        assistant = await self._assistant.get(business.id)
        own = assistant.suggested_questions
        questions = own if own is not None else await self._suggestions.stored(business.id)
        return LinkOut(
            name=name,
            greeting=_greeting(assistant, locale),
            suggested_questions=[question.text(locale) for question in questions],
            contact=assistant.contact,
        )

    async def ask(
        self, public_id: str, client_ip: str | None, request: LinkQuestionRequest, now: datetime
    ) -> LinkAnswerOut:
        """Before the model, in the order of the visitors' path (plan, Phase 8):
        the business, the spam guard, the per-IP backup, whether the channel
        answers, then the month's limit; the answer then applies the similarity
        threshold. Raises SpamBlockedError, the spec's not-found error,
        RateLimitedError, ChatNotAvailableError and ConversationNotFoundError.
        Any other failure once the question is counted gives it back, to the
        month and to the spam guard, before it's raised."""
        token = self._token(request.visitor_token, now)
        business = await self._spec.find(BusinessService(self._session), public_id)
        message = SpamMessage(
            scope=self._spec.unknown_scope if business is None else str(business.id),
            visitor=token.visitor_id,
            ip=client_ip,
            question=request.question,
        )
        self._check_spam(message, now)
        if business is None:
            raise self._spec.not_found()
        decision = self._rate_limiter.hit(f"{business.id}:{client_ip or UNKNOWN_CLIENT}", now)
        if not decision.is_allowed:
            raise RateLimitedError(math.ceil(decision.retry_after.total_seconds()))
        await bind_business(self._session, business.id)
        await self._open_name(business)
        if request.conversation_id is not None:
            await self._conversations.check_conversation(
                business.id, request.conversation_id, self._spec.channel
            )

        month = utc_month(now)
        limit = self._rules.monthly_limit
        if (
            await limits_repository.reserve_monthly_question(
                self._session, business.id, month, limit=limit
            )
            is None
        ):
            logger.info("%s_month_used business_id=%s", self._spec.channel, business.id)
            raise ChatNotAvailableError()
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
                self._spec.channel,
            )
        except Exception:
            # As in the demo: the time cap can leave the connection unusable,
            # so the question goes back on a fresh one.
            self._spam_guard.give_back(message, now)
            await self._session.invalidate()
            await limits_repository.give_back_monthly_question(self._session, business.id, month)
            await self._session.commit()
            raise
        logger.info(
            "%s_answered message_id=%s total_ms=%s",
            self._spec.channel,
            recorded.message_id,
            answer.timings.total_ms,
        )
        return LinkAnswerOut(
            conversation_id=recorded.conversation_id,
            answerable=answer.answerable,
            refusal_kind=refusal_kind(answer.refusal_reason),
            answer=answer.answer,
            language=answer.language,
            passages=[
                DemoPassageOut.model_validate(passage.model_dump(include=VISITOR_PASSAGE_FIELDS))
                for passage in answer.passages
            ],
            visitor_token=token.value,
            visitor_token_expires_at=token.expires_at,
        )

    async def _open_name(self, business: Business) -> str:
        """The business's name, if the channel answers now (plan, 8.2c): it's
        on, the business has a name, and its owner is on the owner list until
        8.4. Raises ChatNotAvailableError otherwise."""
        name = await self._assistant.business_name(business.id)
        is_open = business.owner_user_id in self._rules.owner_ids and (
            await self._spec.is_on(self._session, business.id)
        )
        if name is None or not is_open:
            raise ChatNotAvailableError()
        return name

    def _token(self, value: str | None, now: datetime) -> VisitorToken:
        """The visitor's token while it lasts; else a new visitor's (ADR 0008)."""
        secret = self._rules.token_secret
        token = None if value is None else read_visitor_token(value, secret, now)
        return token or sign_visitor_token(new_visitor_id(), now, secret)

    def _check_spam(self, message: SpamMessage, now: datetime) -> None:
        block = self._spam_guard.check(message, now)
        if block is None:
            return
        if block.rule is not None:
            # Which rule, to tune the thresholds (plan, 10.3); never who or what.
            logger.info("spam_blocked rule=%s", block.rule)
        raise SpamBlockedError(block.until, now)


def _greeting(assistant: AssistantOut, locale: Locale) -> str | None:
    """In `locale`, or in the other language when the owner wrote only that
    (plan, 5.6)."""
    own, other = (
        (assistant.greeting_en, assistant.greeting_es)
        if locale == "en"
        else (assistant.greeting_es, assistant.greeting_en)
    )
    return own or other
