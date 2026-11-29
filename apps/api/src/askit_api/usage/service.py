from dataclasses import dataclass
from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant.service import AssistantService
from askit_api.billing.service import BillingService
from askit_api.businesses.models import Business
from askit_api.chat.service import TestChatService
from askit_api.conversations.constants import (
    DEMO_CHANNEL,
    LINK_CHANNEL,
    TEST_CHANNEL,
    WIDGET_CHANNEL,
)
from askit_api.conversations.service import ConversationsService
from askit_api.documents.service import DocumentsService
from askit_api.limits import repository as limits_repository
from askit_api.limits.helpers import Period, limit_level
from askit_api.uncovered.service import UncoveredService
from askit_api.usage import repository
from askit_api.usage.constants import OVERVIEW_LATEST_QUESTIONS, OVERVIEW_UNCOVERED_GROUPS
from askit_api.usage.helpers import ANSWERED, CUSTOMER_CHANNELS, Breakdown, breakdown, count_by_day
from askit_api.usage.schemas import (
    ChannelCountsOut,
    ChecklistOut,
    DayCountOut,
    LanguageCountsOut,
    MonthlyQuestionsOut,
    NotCountedOut,
    OverviewOut,
    PeriodOut,
    ResultCountsOut,
    StorageOut,
    UsageOut,
)
from askit_api.widget.service import WidgetService


@dataclass(frozen=True)
class Activity:
    """The period's questions, as Usage and Overview both show them."""

    questions: MonthlyQuestionsOut
    counts: Breakdown
    today: date
    days: list[DayCountOut]


class UsageService:
    """Usage (plan, 8.6). Each figure comes from its own feature: the period
    from billing, the count from the counter the limit enforces, the space
    from Documents and the day from Test my bot. The breakdowns count the
    period's messages. The session must be bound to the business (ADR 0001)."""

    def __init__(
        self,
        session: AsyncSession,
        *,
        billing: BillingService,
        documents: DocumentsService,
        test_chat: TestChatService,
        monthly_limit: int,
    ) -> None:
        self._session = session
        self._billing = billing
        self._documents = documents
        self._test_chat = test_chat
        self._monthly_limit = monthly_limit

    async def questions(self, business: Business, now: datetime) -> MonthlyQuestionsOut:
        """The period's customer questions against the limit: the notice and
        the bell."""
        _, questions = await self._questions(business, now)
        return questions

    async def activity(self, business: Business, zone: ZoneInfo, now: datetime) -> Activity:
        period, questions = await self._questions(business, now)
        counts = breakdown(await repository.count_questions(self._session, business.id, period))
        times = await repository.customer_question_times(self._session, business.id, period)
        return Activity(
            questions=questions,
            counts=counts,
            today=now.astimezone(zone).date(),
            days=[
                DayCountOut(day=day, questions=asked)
                for day, asked in count_by_day(times, period, zone)
            ],
        )

    async def usage(self, business: Business, zone: ZoneInfo, now: datetime) -> UsageOut:
        activity = await self.activity(business, zone, now)
        counts = activity.counts
        storage = await self._documents.storage_use(business.id)
        return UsageOut(
            questions=activity.questions,
            storage=StorageOut(used_bytes=storage.used_bytes, limit_bytes=storage.limit_bytes),
            test_today=await self._test_chat.quota(business.id, now),
            today=activity.today,
            days=activity.days,
            channels=ChannelCountsOut(
                link=counts.channels[LINK_CHANNEL], widget=counts.channels[WIDGET_CHANNEL]
            ),
            languages=LanguageCountsOut(en=counts.languages["en"], es=counts.languages["es"]),
            results=_results_out(counts),
            not_counted=NotCountedOut(
                test=counts.not_counted[TEST_CHANNEL], demo=counts.not_counted[DEMO_CHANNEL]
            ),
        )

    async def _questions(
        self, business: Business, now: datetime
    ) -> tuple[Period, MonthlyQuestionsOut]:
        access = await self._billing.access_for(business.owner_user_id, now)
        period = access.period
        used = await limits_repository.count_monthly_questions(self._session, business.id, period)
        limit = self._monthly_limit
        return period, MonthlyQuestionsOut(
            used=used,
            limit=limit,
            level=limit_level(used, limit),
            period=PeriodOut(
                start=period.start,
                end=period.end,
                kind=access.period_kind,
                renews=not access.ends_with_its_period,
            ),
        )


@dataclass(frozen=True)
class OverviewSources:
    """The features Overview reads, each through its own service (plan, 8.6)."""

    usage: UsageService
    documents: DocumentsService
    assistant: AssistantService
    widget: WidgetService
    test_chat: TestChatService
    uncovered: UncoveredService
    conversations: ConversationsService


class OverviewService:
    """The dashboard's home (plan, 8.6; design 2i): the customers only."""

    def __init__(self, sources: OverviewSources) -> None:
        self._sources = sources

    async def overview(self, business: Business, zone: ZoneInfo, now: datetime) -> OverviewOut:
        sources = self._sources
        activity = await sources.usage.activity(business, zone, now)
        return OverviewOut(
            questions=activity.questions,
            results=_results_out(activity.counts),
            today=activity.today,
            days=activity.days,
            checklist=await self._checklist(business),
            uncovered=await sources.uncovered.most_asked_open(
                business.id, limit=OVERVIEW_UNCOVERED_GROUPS
            ),
            latest=await sources.conversations.latest_questions(
                business.id, channels=CUSTOMER_CHANNELS, limit=OVERVIEW_LATEST_QUESTIONS
            ),
        )

    async def _checklist(self, business: Business) -> ChecklistOut:
        sources = self._sources
        assistant = await sources.assistant.get(business.id)
        channels = await sources.widget.get(business)
        link, widget = channels.link, channels.widget
        return ChecklistOut(
            has_ready_document=await sources.documents.has_ready_document(business.id),
            has_name_and_greeting=assistant.name is not None
            and bool(assistant.greeting_es or assistant.greeting_en),
            has_contact=assistant.contact is not None,
            has_tested=await sources.test_chat.has_asked(business.id),
            is_shared=(link.address is not None and link.enabled)
            or (widget.enabled and bool(widget.allowed_origins)),
        )


def _results_out(counts: Breakdown) -> ResultCountsOut:
    return ResultCountsOut(
        answered=counts.results[ANSWERED],
        not_documented=counts.results["not_documented"],
        off_topic=counts.results["off_topic"],
    )
