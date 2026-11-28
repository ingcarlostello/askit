"""The limits in time (rules, 9 and 14): pure, with "now" as a parameter. The
daily count starts again at 00:00 UTC, the same for everyone."""

from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from typing import Literal

from askit_api.limits.constants import NEAR_LIMIT_PERCENT

# How close a business is to its period's questions (plan, 8.6): past 80 %, or
# at the limit, when its link and widget stop answering.
type LimitLevel = Literal["near", "reached"]


@dataclass(frozen=True)
class Period:
    """What a count runs over: from `start` up to, but not including, `end`."""

    start: datetime
    end: datetime


def utc_day(now: datetime) -> date:
    """The UTC day a question counts toward."""
    return now.astimezone(UTC).date()


def next_utc_midnight(now: datetime) -> datetime:
    """The next 00:00 UTC, when the day's questions come back."""
    return datetime.combine(utc_day(now) + timedelta(days=1), time.min, tzinfo=UTC)


def utc_month(now: datetime) -> Period:
    """The calendar month in UTC: the monthly limit's period without a
    subscription (plan, 10.3). From 8.4, a subscription's follows Polar's
    billing cycle instead."""
    utc = now.astimezone(UTC)
    start = datetime(utc.year, utc.month, 1, tzinfo=UTC)
    end = datetime(utc.year + utc.month // 12, utc.month % 12 + 1, 1, tzinfo=UTC)
    return Period(start, end)


def questions_left(used: int, per_day: int) -> int:
    return max(per_day - used, 0)


def near_limit_threshold(limit: int) -> int:
    """The first count at 80 % of the limit or more: 1,600 of 2,000."""
    return -(-limit * NEAR_LIMIT_PERCENT // 100)


def limit_level(used: int, limit: int) -> LimitLevel | None:
    if used >= limit:
        return "reached"
    if used >= near_limit_threshold(limit):
        return "near"
    return None


def level_threshold(level: LimitLevel, limit: int) -> int:
    """The first count of a level."""
    return limit if level == "reached" else near_limit_threshold(limit)


def due_warning(
    used: int, limit: int, *, is_near_sent: bool, is_reached_sent: bool
) -> LimitLevel | None:
    """The warning a count calls for that nobody claimed yet (plan, 8.6b). The
    80 % never goes once the 100 % went: a question given back at the limit
    brings the count under it again."""
    level = limit_level(used, limit)
    if level == "reached" and not is_reached_sent:
        return "reached"
    if level == "near" and not (is_near_sent or is_reached_sent):
        return "near"
    return None
