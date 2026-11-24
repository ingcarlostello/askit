import logging
import math
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.core.errors import RateLimitedError
from askit_api.core.i18n import Locale
from askit_api.core.legal import DATA_POLICY_VERSION
from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.email.base import EmailError, EmailMessage, EmailSender
from askit_api.email.launch import render_launch_email
from askit_api.waitlist import repository
from askit_api.waitlist.constants import UNKNOWN_CLIENT
from askit_api.waitlist.repository import NewWaitlistEntry
from askit_api.waitlist.schemas import JoinWaitlistRequest

logger = logging.getLogger(__name__)


class WaitlistService:
    def __init__(self, session: AsyncSession, rate_limiter: SlidingWindowRateLimiter) -> None:
        self._session = session
        self._rate_limiter = rate_limiter

    async def join(
        self, request: JoinWaitlistRequest, client_ip: str | None, now: datetime
    ) -> None:
        """Adds the person to the waitlist.

        A new email and one already on the list get the same result, so the
        API never reveals who signed up. No email is sent now: the only email
        is the launch notice (plan, Phase 3).
        """
        decision = self._rate_limiter.hit(client_ip or UNKNOWN_CLIENT, now)
        if not decision.is_allowed:
            raise RateLimitedError(math.ceil(decision.retry_after.total_seconds()))

        entry_id = await repository.insert_unless_listed(
            self._session,
            NewWaitlistEntry(
                name=request.name,
                email=request.email.lower(),
                business_type=request.business_type,
                locale=request.locale,
                consented_at=now,
                policy_version=DATA_POLICY_VERSION,
            ),
        )
        await self._session.commit()
        logger.info("waitlist_join is_new=%s", entry_id is not None)


@dataclass(frozen=True)
class LaunchEmailRun:
    sent: int
    failed: int


async def pending_launch_emails(session: AsyncSession) -> dict[str, int]:
    """Who hasn't had the launch email yet, per language."""
    return await repository.count_without_launch_email(session)


class LaunchEmailService:
    """The launch email (plan, 7k): once per person, in the language they
    signed up in. Each entry is marked as soon as its email goes, so a run
    that stops halfway picks up where it left off."""

    def __init__(
        self, session: AsyncSession, sender: EmailSender, *, questions_per_day: int
    ) -> None:
        self._session = session
        self._sender = sender
        self._questions_per_day = questions_per_day

    async def send(self, now: datetime, limit: int) -> LaunchEmailRun:
        """Sends to whoever hasn't had it, oldest first, up to limit. A failed
        email leaves its entry pending and the rest go on."""
        recipients = await repository.recipients_without_launch_email(self._session, limit)
        sent = failed = 0
        for recipient in recipients:
            try:
                await self._sender.send(
                    self._message(
                        recipient.locale,
                        to=recipient.email,
                        name=recipient.name,
                        idempotency_key=f"launch-email/{recipient.id}",
                    )
                )
            except EmailError as error:
                failed += 1
                logger.warning("launch_email_failed entry_id=%s reason=%s", recipient.id, error)
                continue
            await repository.mark_launch_email_sent(self._session, recipient.id, now)
            await self._session.commit()
            sent += 1
        logger.info("launch_email_run sent=%s failed=%s", sent, failed)
        return LaunchEmailRun(sent=sent, failed=failed)

    async def send_test(self, to: str, *, name: str, run_id: str) -> None:
        """Both languages to one address, for review; the waitlist isn't
        touched. run_id keeps each test from being taken for the last one."""
        locales: tuple[Locale, ...] = ("es", "en")
        for locale in locales:
            await self._sender.send(
                self._message(
                    locale, to=to, name=name, idempotency_key=f"launch-email-test/{run_id}/{locale}"
                )
            )
        logger.info("launch_email_test sent=2")

    def _message(self, locale: Locale, *, to: str, name: str, idempotency_key: str) -> EmailMessage:
        email = render_launch_email(locale, name=name, questions_per_day=self._questions_per_day)
        return EmailMessage(
            to=to,
            subject=email.subject,
            text=email.text,
            html=email.html,
            idempotency_key=idempotency_key,
        )
