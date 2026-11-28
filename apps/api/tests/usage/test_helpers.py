"""Usage's days in the owner's time zone and its breakdowns (plan, 8.6), at the
period's edges (rules, 14)."""

from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

from askit_api.limits.helpers import Period
from askit_api.usage.helpers import QuestionGroup, breakdown, count_by_day, local_days

BOGOTA = ZoneInfo("America/Bogota")
KOLKATA = ZoneInfo("Asia/Kolkata")
NOVEMBER = Period(datetime(2026, 11, 1, tzinfo=UTC), datetime(2026, 12, 1, tzinfo=UTC))
POLAR_PERIOD = Period(
    datetime(2026, 11, 10, 9, 0, tzinfo=UTC), datetime(2026, 12, 10, 9, 0, tzinfo=UTC)
)
TICK = timedelta(microseconds=1)


def test_the_calendar_month_in_utc_starts_the_evening_before_in_bogota() -> None:
    days = local_days(NOVEMBER, BOGOTA)

    assert (days[0], days[-1], len(days)) == (date(2026, 10, 31), date(2026, 11, 30), 31)


def test_in_utc_the_month_is_its_own_days() -> None:
    days = local_days(NOVEMBER, ZoneInfo("UTC"))

    assert (days[0], days[-1], len(days)) == (date(2026, 11, 1), date(2026, 11, 30), 30)


def test_a_half_hour_zone_ends_the_month_on_the_1st() -> None:
    days = local_days(NOVEMBER, KOLKATA)

    assert (days[0], days[-1]) == (date(2026, 11, 1), date(2026, 12, 1))


def test_polar_s_period_runs_from_its_first_local_day_to_its_last() -> None:
    days = local_days(POLAR_PERIOD, BOGOTA)

    assert (days[0], days[-1], len(days)) == (date(2026, 11, 10), date(2026, 12, 10), 31)


def test_each_question_counts_on_its_local_day_and_every_day_shows() -> None:
    instants = [
        NOVEMBER.start,  # 19:00 on Oct 31 in Bogota
        datetime(2026, 11, 1, 4, 59, tzinfo=UTC),  # still Oct 31 there
        datetime(2026, 11, 1, 5, 0, tzinfo=UTC),  # Nov 1's first minute
        NOVEMBER.end - TICK,  # Nov 30, 18:59:59.999999
    ]

    counts = dict(count_by_day(instants, NOVEMBER, BOGOTA))

    assert len(counts) == 31
    assert counts[date(2026, 10, 31)] == 2
    assert counts[date(2026, 11, 1)] == 1
    assert counts[date(2026, 11, 30)] == 1
    assert sum(counts.values()) == 4


def test_kolkata_s_half_hour_puts_a_late_question_on_the_next_day() -> None:
    counts = dict(count_by_day([datetime(2026, 11, 20, 18, 30, tzinfo=UTC)], NOVEMBER, KOLKATA))

    assert (counts[date(2026, 11, 20)], counts[date(2026, 11, 21)]) == (0, 1)


def test_the_breakdown_counts_customers_and_keeps_test_and_demo_apart() -> None:
    counts = breakdown(
        [
            QuestionGroup("link", "es", None, 5),
            QuestionGroup("link", "en", "NOT_ANSWERABLE", 2),
            QuestionGroup("widget", "es", "OFF_TOPIC", 1),
            QuestionGroup("widget", "es", "BELOW_THRESHOLD", 3),
            QuestionGroup("test", "es", None, 4),
            QuestionGroup("demo", "en", "NOT_ANSWERABLE", 6),
        ]
    )

    assert counts.channels == {"link": 7, "widget": 4}
    assert counts.languages == {"es": 9, "en": 2}
    assert counts.results == {"answered": 5, "not_documented": 2, "off_topic": 4}
    assert counts.not_counted == {"test": 4, "demo": 6}
