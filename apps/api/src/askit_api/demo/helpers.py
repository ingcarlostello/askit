"""The demo's daily limit in time (rules, 9 and 14): pure, with "now" as a
parameter. The count starts again at 00:00 UTC, the same for everyone."""

from datetime import UTC, date, datetime, time, timedelta


def demo_day(now: datetime) -> date:
    """The UTC day a question counts toward."""
    return now.astimezone(UTC).date()


def next_reset(now: datetime) -> datetime:
    """The next 00:00 UTC, when every account has its questions back."""
    return datetime.combine(demo_day(now) + timedelta(days=1), time.min, tzinfo=UTC)


def questions_left(used: int, per_day: int) -> int:
    return max(per_day - used, 0)
