from datetime import UTC, datetime

from fastapi import Request

from askit_api.limits.spam import SpamGuard


def get_now() -> datetime:
    """The time the daily limits count by; tests replace it to cross a day."""
    return datetime.now(UTC)


def get_spam_guard(request: Request) -> SpamGuard:
    """The app's spam guard, the same for every visitor path (plan, 10.3)."""
    guard: SpamGuard = request.app.state.spam_guard
    return guard
