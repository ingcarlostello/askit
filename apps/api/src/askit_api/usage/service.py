from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.billing.service import BillingService
from askit_api.businesses.models import Business
from askit_api.chat.service import TestChatService
from askit_api.conversations.constants import (
    DEMO_CHANNEL,
    LINK_CHANNEL,
    TEST_CHANNEL,
    WIDGET_CHANNEL,
)
from askit_api.documents.service import DocumentsService
from askit_api.limits import repository as limits_repository
from askit_api.limits.helpers import Period, limit_level
from askit_api.usage import repository
from askit_api.usage.helpers import ANSWERED, breakdown, count_by_day
from askit_api.usage.schemas import (
    ChannelCountsOut,
    DayCountOut,
    LanguageCountsOut,
    MonthlyQuestionsOut,
    NotCountedOut,
    PeriodOut,
    ResultCountsOut,
    StorageOut,
    UsageOut,
)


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

    async def usage(self, business: Business, zone: ZoneInfo, now: datetime) -> UsageOut:
        period, questions = await self._questions(business, now)
        counts = breakdown(await repository.count_questions(self._session, business.id, period))
        times = await repository.customer_question_times(self._session, business.id, period)
        storage = await self._documents.storage_use(business.id)
        return UsageOut(
            questions=questions,
            storage=StorageOut(used_bytes=storage.used_bytes, limit_bytes=storage.limit_bytes),
            test_today=await self._test_chat.quota(business.id, now),
            today=now.astimezone(zone).date(),
            days=[
                DayCountOut(day=day, questions=asked)
                for day, asked in count_by_day(times, period, zone)
            ],
            channels=ChannelCountsOut(
                link=counts.channels[LINK_CHANNEL], widget=counts.channels[WIDGET_CHANNEL]
            ),
            languages=LanguageCountsOut(en=counts.languages["en"], es=counts.languages["es"]),
            results=ResultCountsOut(
                answered=counts.results[ANSWERED],
                not_documented=counts.results["not_documented"],
                off_topic=counts.results["off_topic"],
            ),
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
