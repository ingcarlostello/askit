import math
from datetime import UTC, datetime

from askit_api.core.errors import AppError


class DailyLimitReachedError(AppError):
    """The day's questions are used; they come back at 00:00 UTC."""

    status_code = 429

    def __init__(self, questions_per_day: int, resets_at: datetime, now: datetime) -> None:
        # Written as the API writes every UTC time: "2026-11-13T00:00:00Z".
        when = resets_at.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        super().__init__({"questions_per_day": questions_per_day, "resets_at": when})
        self.retry_after_seconds = max(1, math.ceil((resets_at - now).total_seconds()))

    def headers(self) -> dict[str, str]:
        return {"Retry-After": str(self.retry_after_seconds)}


class SpamBlockedError(AppError):
    """The spam guard turned the message away (plan, 10.3): not stored, not
    counted, and its visitor may write again at `blocked_until`."""

    code = "SPAM_BLOCKED"
    status_code = 429

    def __init__(self, blocked_until: datetime, now: datetime) -> None:
        when = blocked_until.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        super().__init__({"blocked_until": when})
        self.retry_after_seconds = max(1, math.ceil((blocked_until - now).total_seconds()))

    def headers(self) -> dict[str, str]:
        return {"Retry-After": str(self.retry_after_seconds)}


class TestLimitReachedError(DailyLimitReachedError):
    """The business asked Test my bot its questions for today (plan, 10.3)."""

    # An error, not a test class for pytest.
    __test__ = False

    code = "TEST_LIMIT_REACHED"
