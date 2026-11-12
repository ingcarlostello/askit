import math
from datetime import UTC, datetime

from askit_api.core.errors import AppError


class DemoBusinessNotFoundError(AppError):
    """No demo business with that slug. A business that isn't a demo is never
    reachable here, whatever its owner."""

    code = "DEMO_BUSINESS_NOT_FOUND"
    status_code = 404


class DemoLimitReachedError(AppError):
    """The account asked its questions for today; they come back at 00:00 UTC."""

    code = "DEMO_LIMIT_REACHED"
    status_code = 429

    def __init__(self, questions_per_day: int, resets_at: datetime, now: datetime) -> None:
        # Written as the API writes every UTC time: "2026-11-13T00:00:00Z".
        when = resets_at.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        super().__init__({"questions_per_day": questions_per_day, "resets_at": when})
        self.retry_after_seconds = max(1, math.ceil((resets_at - now).total_seconds()))

    def headers(self) -> dict[str, str]:
        return {"Retry-After": str(self.retry_after_seconds)}
