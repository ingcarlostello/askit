"""What Usage shows (plan, 8.6). Only the link's and the widget's questions
count toward the plan (10.3); Test my bot's and the demo's show apart."""

from datetime import date, datetime

from pydantic import BaseModel

from askit_api.billing.schemas import PeriodKind
from askit_api.limits.helpers import LimitLevel
from askit_api.limits.schemas import DailyQuotaOut


class PeriodOut(BaseModel):
    """What the customers' questions count over, from the account's access."""

    start: datetime
    # When the count starts again; with `renews` false, when the plan ends.
    end: datetime
    kind: PeriodKind
    # False for a plan canceled for this period's end: no period follows.
    renews: bool


class MonthlyQuestionsOut(BaseModel):
    """The period's customer questions, from the counter the limit enforces."""

    used: int
    limit: int
    # Past 80 % (near) or at the limit (reached): the notice and the bell.
    level: LimitLevel | None
    period: PeriodOut


class StorageOut(BaseModel):
    """The space the documents' originals take, as Documents counts it."""

    used_bytes: int
    limit_bytes: int


class DayCountOut(BaseModel):
    # A day in the owner's time zone.
    day: date
    questions: int


class ChannelCountsOut(BaseModel):
    link: int
    widget: int


class LanguageCountsOut(BaseModel):
    en: int
    es: int


class ResultCountsOut(BaseModel):
    answered: int
    not_documented: int
    off_topic: int


class NotCountedOut(BaseModel):
    """The period's questions that don't count toward the plan."""

    test: int
    demo: int


class UsageOut(BaseModel):
    questions: MonthlyQuestionsOut
    storage: StorageOut
    test_today: DailyQuotaOut
    # Today in the owner's time zone.
    today: date
    # The customers' questions on every day of the period in the owner's time
    # zone, from the day it starts on to the day it ends on; the days still to
    # come have none.
    days: list[DayCountOut]
    # The period's customer questions by channel, language and result.
    channels: ChannelCountsOut
    languages: LanguageCountsOut
    results: ResultCountsOut
    not_counted: NotCountedOut
