"""The visitors' path (plan, 8.2 and 8.3; ADRs 0008 and 0009): a customer
channel's page and its questions, which only askit.site's server asks for.
Each request brings its channel's spec (visitor.channel_specs); the order of
the checks is the same for all."""

import asyncio
import logging
import math
from dataclasses import dataclass
from datetime import datetime

from pydantic import TypeAdapter
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant.schemas import AssistantOut
from askit_api.assistant.service import AssistantService
from askit_api.billing.service import BillingService
from askit_api.businesses.models import Business
from askit_api.businesses.service import BusinessService
from askit_api.channels import repository as channels_repository
from askit_api.channels.constants import DEFAULT_WIDGET_COLOR, WidgetPosition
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
from askit_api.limits.helpers import Period, due_warning
from askit_api.limits.spam import SpamGuard, SpamMessage
from askit_api.limits.warnings import DueWarning, WarningQueue
from askit_api.suggestions.service import SuggestionsService
from askit_api.uncovered.service import UncoveredRecorder
from askit_api.visitor.channel_specs import ChannelSpec, WidgetSite, widget_spec
from askit_api.visitor.exceptions import ChatNotAvailableError
from askit_api.visitor.schemas import (
    LinkAnswerOut,
    LinkOut,
    LinkQuestionRequest,
    LogoOut,
    WidgetFrameOut,
    WidgetPageOut,
    WidgetQuestionRequest,
)
from askit_api.visitor.tokens import (
    VisitorToken,
    new_visitor_id,
    read_embed_token,
    read_visitor_token,
    sign_embed_token,
    sign_visitor_token,
)
from askit_api.widget import repository as widget_repository

logger = logging.getLogger(__name__)

WIDGET_POSITION: TypeAdapter[WidgetPosition] = TypeAdapter(WidgetPosition)


@dataclass(frozen=True)
class VisitorRules:
    """What the API's settings say about the customer channels."""

    monthly_limit: int
    # Signs the visitor tokens and the embed tokens (visitor.tokens).
    token_secret: bytes


class VisitorService:
    """The visitors of the link and the widget."""

    def __init__(
        self,
        session: AsyncSession,
        answers: AnswerService,
        conversations: ConversationsService,
        *,
        assistant: AssistantService,
        suggestions: SuggestionsService,
        billing: BillingService,
        uncovered: UncoveredRecorder,
        warnings: WarningQueue,
        spam_guard: SpamGuard,
        rate_limiter: SlidingWindowRateLimiter,
        rules: VisitorRules,
    ) -> None:
        self._session = session
        self._answers = answers
        self._conversations = conversations
        self._assistant = assistant
        self._suggestions = suggestions
        self._billing = billing
        self._uncovered = uncovered
        self._warnings = warnings
        self._spam_guard = spam_guard
        self._rate_limiter = rate_limiter
        self._rules = rules

    async def page(self, spec: ChannelSpec, locale: Locale, now: datetime) -> LinkOut:
        """Raises the spec's not-found error and refusals, and
        ChatNotAvailableError, also when the month's questions are used."""
        business, name = await self._open_business(spec, now)
        assistant = await self._assistant.get(business.id)
        own = assistant.suggested_questions
        questions = own if own is not None else await self._suggestions.stored(business.id)
        settings = await channels_repository.find_settings(self._session, business.id)
        logo_version = await widget_repository.find_logo_version(self._session, business.id)
        return LinkOut(
            name=name,
            greeting=_greeting(assistant, locale),
            suggested_questions=[question.text(locale) for question in questions],
            contact=assistant.contact,
            logo=(
                None
                if logo_version is None
                else LogoOut(public_key=business.public_key, version=logo_version)
            ),
            color=DEFAULT_WIDGET_COLOR if settings is None else settings.widget_color,
        )

    async def widget_frame(self, public_key: str, now: datetime) -> WidgetFrameOut:
        """What the loader and the embed page need around the window, while the
        widget answers (plan, 8.3d). Raises WidgetNotFoundError and
        ChatNotAvailableError."""
        business, name = await self._open_business(widget_spec(public_key), now)
        settings = await channels_repository.find_settings(self._session, business.id)
        if settings is None:
            # An open widget always has its settings.
            raise ChatNotAvailableError()
        return WidgetFrameOut(
            name=name,
            color=settings.widget_color,
            position=WIDGET_POSITION.validate_python(settings.widget_position),
            allowed_origins=settings.allowed_origins,
        )

    async def widget_page(
        self, public_key: str, site: str, locale: Locale, now: datetime
    ) -> WidgetPageOut:
        """The window's page on `site`, with an embed token for it. Raises
        WidgetNotFoundError, ChatNotAvailableError and SiteNotAllowedError."""
        page = await self.page(widget_spec(public_key, WidgetSite(site)), locale, now)
        token = sign_embed_token(public_key, site, now, self._rules.token_secret)
        return WidgetPageOut(
            **page.model_dump(),
            embed_token=token.value,
            embed_token_expires_at=token.expires_at,
        )

    async def ask_widget(
        self, public_key: str, client_ip: str | None, request: WidgetQuestionRequest, now: datetime
    ) -> LinkAnswerOut:
        """A question from a widget's window. Its embed token must be one the
        API signed for this widget in the last 12 hours, and its site still on
        the list; both are checked where the path checks that the channel
        answers, so a refused question isn't counted (EMBED_TOKEN_EXPIRED,
        SITE_NOT_ALLOWED)."""
        embed = read_embed_token(request.embed_token, self._rules.token_secret, now)
        site = WidgetSite(
            embed.site if embed is not None and embed.public_key == public_key else None
        )
        return await self.ask(widget_spec(public_key, site), client_ip, request, now)

    async def ask(
        self, spec: ChannelSpec, client_ip: str | None, request: LinkQuestionRequest, now: datetime
    ) -> LinkAnswerOut:
        """Before the model, in the order of the visitors' path (plan, Phase 8):
        the business, the spam guard, the per-IP backup, whether the channel
        answers, then the month's limit; the answer then applies the similarity
        threshold. Raises SpamBlockedError, the spec's not-found error and
        refusals, RateLimitedError, ChatNotAvailableError and
        ConversationNotFoundError. Any other failure once the question is
        counted gives it back, to the month and to the spam guard, before it's
        raised."""
        token = self._token(request.visitor_token, now)
        business = await spec.find(BusinessService(self._session), spec.public_id)
        message = SpamMessage(
            scope=spec.unknown_scope if business is None else str(business.id),
            visitor=token.visitor_id,
            ip=client_ip,
            question=request.question,
        )
        self._check_spam(message, now)
        if business is None:
            raise spec.not_found()
        decision = self._rate_limiter.hit(f"{business.id}:{client_ip or UNKNOWN_CLIENT}", now)
        if not decision.is_allowed:
            raise RateLimitedError(math.ceil(decision.retry_after.total_seconds()))
        await bind_business(self._session, business.id)
        _, month = await self._open_channel(spec, business, now)
        if request.conversation_id is not None:
            await self._conversations.check_conversation(
                business.id, request.conversation_id, spec.channel
            )

        limit = self._rules.monthly_limit
        reservation = await limits_repository.reserve_monthly_question(
            self._session, business.id, month, limit=limit
        )
        if reservation is None:
            logger.info("%s_month_used business_id=%s", spec.channel, business.id)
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
                spec.channel,
            )
        except Exception:
            # As in the demo: the time cap can leave the connection unusable,
            # so the question goes back on a fresh one.
            self._spam_guard.give_back(message, now)
            await self._session.invalidate()
            await limits_repository.give_back_monthly_question(self._session, business.id, month)
            await self._session.commit()
            raise
        # Outside the give-back: the reply is stored and counted by now (8.5a2).
        await self._uncovered.record(business.id, recorded.message_id, answer, spec.channel)
        level = due_warning(
            reservation.questions,
            limit,
            is_near_sent=reservation.is_near_sent,
            is_reached_sent=reservation.is_reached_sent,
        )
        if level is not None:
            self._warnings.add(DueWarning(business.id, business.owner_user_id, month, level), now)
        logger.info(
            "%s_answered message_id=%s total_ms=%s",
            spec.channel,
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

    async def _open_business(self, spec: ChannelSpec, now: datetime) -> tuple[Business, str]:
        """The business and its name, bound to the session, if its channel
        answers now and its month has questions left."""
        business = await spec.find(BusinessService(self._session), spec.public_id)
        if business is None:
            raise spec.not_found()
        await bind_business(self._session, business.id)
        name, month = await self._open_channel(spec, business, now)
        used = await limits_repository.count_monthly_questions(self._session, business.id, month)
        if used >= self._rules.monthly_limit:
            raise ChatNotAvailableError()
        return business, name

    async def _open_channel(
        self, spec: ChannelSpec, business: Business, now: datetime
    ) -> tuple[str, Period]:
        """The business's name and the period its questions count over, if the
        channel answers now (plans 8.2c and 8.4b): the business has a name, its
        owner has access (comp, or a subscription still open, in its grace
        included), and the spec finds the channel open."""
        name = await self._assistant.business_name(business.id)
        access = await self._billing.access_for(business.owner_user_id, now)
        if name is None or access.state != "open":
            raise ChatNotAvailableError()
        await spec.check_open(self._session, business.id)
        return name, access.period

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
