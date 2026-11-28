from datetime import UTC, datetime
from typing import Annotated

from fastapi import BackgroundTasks, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from askit_api.billing.service import BillingRules
from askit_api.core.config import Settings, get_settings
from askit_api.email.base import EmailSender
from askit_api.limits.spam import SpamGuard
from askit_api.limits.warnings import DueWarning, LimitWarningSender


def get_now() -> datetime:
    """The time the daily limits count by; tests replace it to cross a day."""
    return datetime.now(UTC)


def get_spam_guard(request: Request) -> SpamGuard:
    """The app's spam guard, the same for every visitor path (plan, 10.3)."""
    guard: SpamGuard = request.app.state.spam_guard
    return guard


def get_email_sender(request: Request) -> EmailSender | None:
    """The app's Resend client, or None without RESEND_API_KEY (tests replace
    it)."""
    sender: EmailSender | None = request.app.state.email_sender
    return sender


class LimitWarningQueue:
    """Sends the due warnings after the response, with FastAPI's background
    tasks (rules, 5): the only place that knows how they're scheduled."""

    def __init__(self, tasks: BackgroundTasks, sender: LimitWarningSender | None) -> None:
        self._tasks = tasks
        self._sender = sender

    def add(self, warning: DueWarning, now: datetime) -> None:
        # Without a key, nothing goes: create_app logged email_disabled.
        if self._sender is not None:
            self._tasks.add_task(self._sender.send, warning, now)


def get_limit_warning_queue(
    request: Request,
    tasks: BackgroundTasks,
    email: Annotated[EmailSender | None, Depends(get_email_sender)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> LimitWarningQueue:
    if email is None:
        return LimitWarningQueue(tasks, None)
    # The sender opens its own sessions: it runs after the response, when the
    # request's session is done.
    sessions: async_sessionmaker[AsyncSession] = request.app.state.session_factory
    return LimitWarningQueue(
        tasks,
        LimitWarningSender(
            sessions,
            email,
            rules=BillingRules.from_settings(settings),
            monthly_limit=settings.monthly_question_limit,
        ),
    )
