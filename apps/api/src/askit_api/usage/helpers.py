"""Usage's arithmetic (rules, 9): pure, with the period and the owner's time
zone as parameters."""

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Final
from zoneinfo import ZoneInfo

from askit_api.conversations.constants import LINK_CHANNEL, WIDGET_CHANNEL
from askit_api.conversations.helpers import refusal_kind
from askit_api.limits.helpers import Period

# The channels whose questions count toward the plan (plan, 10.3).
CUSTOMER_CHANNELS: Final = (LINK_CHANNEL, WIDGET_CHANNEL)
ANSWERED: Final = "answered"

# A period ends just before `end`.
_LAST_INSTANT: Final = timedelta(microseconds=1)


@dataclass(frozen=True)
class QuestionGroup:
    """How many of the period's questions share a channel, a language and a
    refusal reason (None for an answer)."""

    channel: str
    language: str
    refusal_reason: str | None
    questions: int


@dataclass(frozen=True)
class Breakdown:
    """The customers' questions by channel, language and result; the rest by
    channel."""

    channels: Counter[str]
    languages: Counter[str]
    results: Counter[str]
    not_counted: Counter[str]


def local_days(period: Period, zone: ZoneInfo) -> list[date]:
    """Every day of the period in `zone`, from the day it starts on to the day
    it ends on."""
    first = period.start.astimezone(zone).date()
    last = (period.end - _LAST_INSTANT).astimezone(zone).date()
    return [first + timedelta(days=offset) for offset in range((last - first).days + 1)]


def count_by_day(
    instants: Iterable[datetime], period: Period, zone: ZoneInfo
) -> list[tuple[date, int]]:
    """How many of `instants` fall on each day of the period in `zone`."""
    counts = Counter(instant.astimezone(zone).date() for instant in instants)
    return [(day, counts[day]) for day in local_days(period, zone)]


def breakdown(groups: Iterable[QuestionGroup]) -> Breakdown:
    channels: Counter[str] = Counter()
    languages: Counter[str] = Counter()
    results: Counter[str] = Counter()
    not_counted: Counter[str] = Counter()
    for group in groups:
        if group.channel not in CUSTOMER_CHANNELS:
            not_counted[group.channel] += group.questions
            continue
        channels[group.channel] += group.questions
        languages[group.language] += group.questions
        results[refusal_kind(group.refusal_reason) or ANSWERED] += group.questions
    return Breakdown(channels, languages, results, not_counted)
