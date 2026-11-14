"""The daily limits' day: it starts at 00:00 UTC for everyone (rules, 14)."""

from datetime import UTC, date, datetime, timedelta, timezone

import pytest

from askit_api.limits.helpers import next_utc_midnight, questions_left, utc_day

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


def test_questions_left_never_goes_below_zero() -> None:
    assert (questions_left(0, 10), questions_left(10, 10), questions_left(12, 10)) == (10, 0, 0)
