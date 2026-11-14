from askit_api.core.errors import AppError
from askit_api.limits.exceptions import DailyLimitReachedError


class DemoBusinessNotFoundError(AppError):
    """No demo business with that slug. A business that isn't a demo is never
    reachable here, whatever its owner."""

    code = "DEMO_BUSINESS_NOT_FOUND"
    status_code = 404


class DemoLimitReachedError(DailyLimitReachedError):
    """The account asked its questions for today; they come back at 00:00 UTC."""

    code = "DEMO_LIMIT_REACHED"
