from askit_api.core.errors import AppError


class UncoveredGroupNotFoundError(AppError):
    """No such group in this business: never one, or gone with its last
    question."""

    code = "UNCOVERED_GROUP_NOT_FOUND"
    status_code = 404


class InvalidPeriodError(AppError):
    """A list's period that starts after now, or too far back (PERIOD_MAX).
    The web always sends a valid one, so it's reported like any invalid
    parameter."""

    code = "VALIDATION_ERROR"
    status_code = 422

    def __init__(self) -> None:
        super().__init__({"fields": ["since"]})
