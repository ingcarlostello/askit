"""The limits' periods (rules, 14): the daily limits' day starts at 00:00 UTC
for everyone, and without a subscription the monthly limit's month is the
calendar month in UTC."""

from datetime import UTC, date, datetime, timedelta, timezone

import pytest

from askit_api.limits.helpers import (
    Period,
    due_warning,
    limit_level,
    near_limit_threshold,
    next_utc_midnight,
    questions_left,
    utc_day,
    utc_month,
)

BOGOTA = timezone(timedelta(hours=-5))


@pytest.mark.parametrize(
    ("now", "day", "reset"),
    [
        pytest.param(
            datetime(2026, 11, 12, 0, 0, 0, tzinfo=UTC),
            date(2026, 11, 12),
            datetime(2026, 11, 13, tzinfo=UTC),
            id="midnight-starts-a-new-day",
        ),
        pytest.param(
            datetime(2026, 11, 12, 23, 59, 59, tzinfo=UTC),
            date(2026, 11, 12),
            datetime(2026, 11, 13, tzinfo=UTC),
            id="last-second-of-the-day",
        ),
        pytest.param(
            datetime(2026, 11, 12, 20, 0, tzinfo=BOGOTA),
            date(2026, 11, 13),
            datetime(2026, 11, 14, tzinfo=UTC),
            id="evening-in-bogota-is-tomorrow-in-utc",
        ),
        pytest.param(
            datetime(2026, 12, 31, 23, 30, tzinfo=UTC),
            date(2026, 12, 31),
            datetime(2027, 1, 1, tzinfo=UTC),
            id="new-year",
        ),
    ],
)
def test_the_day_and_its_reset_follow_utc(now: datetime, day: date, reset: datetime) -> None:
    assert (utc_day(now), next_utc_midnight(now)) == (day, reset)


NOVEMBER = Period(datetime(2026, 11, 1, tzinfo=UTC), datetime(2026, 12, 1, tzinfo=UTC))
DECEMBER = Period(datetime(2026, 12, 1, tzinfo=UTC), datetime(2027, 1, 1, tzinfo=UTC))


@pytest.mark.parametrize(
    ("now", "month"),
    [
        pytest.param(datetime(2026, 11, 1, 0, 0, 0, tzinfo=UTC), NOVEMBER, id="first-second"),
        pytest.param(datetime(2026, 11, 30, 23, 59, 59, tzinfo=UTC), NOVEMBER, id="last-second"),
        pytest.param(
            datetime(2026, 12, 31, 12, 0, tzinfo=UTC), DECEMBER, id="december-ends-in-2027"
        ),
        pytest.param(
            datetime(2026, 11, 30, 20, 0, tzinfo=BOGOTA),
            DECEMBER,
            id="last-evening-in-bogota-is-december-in-utc",
        ),
    ],
)
def test_the_month_is_the_calendar_month_in_utc(now: datetime, month: Period) -> None:
    assert utc_month(now) == month


def test_questions_left_never_goes_below_zero() -> None:
    assert (questions_left(0, 10), questions_left(10, 10), questions_left(12, 10)) == (10, 0, 0)


@pytest.mark.parametrize(
    ("limit", "threshold"),
    [(2000, 1600), (5, 4), (3, 3), (1, 1), (7, 6)],
)
def test_the_near_notice_starts_at_80_percent_rounded_up(limit: int, threshold: int) -> None:
    assert near_limit_threshold(limit) == threshold


@pytest.mark.parametrize(
    ("used", "near_sent", "reached_sent", "due"),
    [
        pytest.param(1599, False, False, None, id="under-80"),
        pytest.param(1600, False, False, "near", id="80-percent"),
        pytest.param(1601, True, False, None, id="80-already-sent"),
        pytest.param(2000, True, False, "reached", id="the-limit"),
        pytest.param(2000, False, False, "reached", id="the-limit-straight-away"),
        pytest.param(2000, True, True, None, id="both-sent"),
        pytest.param(1999, False, True, None, id="given-back-after-the-100"),
    ],
)
def test_a_warning_is_due_once_per_level_and_never_the_80_after_the_100(
    used: int, near_sent: bool, reached_sent: bool, due: str | None
) -> None:
    assert due_warning(used, 2000, is_near_sent=near_sent, is_reached_sent=reached_sent) == due


def test_the_level_is_near_from_80_percent_and_reached_at_the_limit() -> None:
    assert [limit_level(used, 2000) for used in (0, 1599, 1600, 1999, 2000)] == [
        None,
        None,
        "near",
        "near",
        "reached",
    ]
