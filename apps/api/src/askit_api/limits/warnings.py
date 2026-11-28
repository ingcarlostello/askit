"""The 80 % and 100 % warnings by email (plan, 8.6b). The visitors' path asks
for one after a link or widget answer is stored and counted, never for a
question given back. It runs after the response, in sessions of its own, and
goes at most once per level and period: its marker is claimed before the
email is sent. If the send fails, the dashboard's notice remains."""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from askit_api.billing.service import BillingRules, BillingService
from askit_api.core.db import bind_business
from askit_api.core.i18n import Locale
from askit_api.core.monitoring import report_unexpected
from askit_api.email.base import EmailError, EmailMessage, EmailSender
from askit_api.email.limit_warning import PeriodEnd, render_limit_warning
from askit_api.limits import repository
from askit_api.limits.helpers import LimitLevel, Period

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DueWarning:
    business_id: UUID
    owner_user_id: str
    period: Period
    level: LimitLevel


class WarningQueue(Protocol):
    """How the visitors' path asks for a warning (limits.dependencies)."""

    def add(self, warning: DueWarning, now: datetime) -> None: ...


class LimitWarningSender:
    def __init__(
        self,
        sessions: async_sessionmaker[AsyncSession],
        email: EmailSender,
        *,
        rules: BillingRules,
        monthly_limit: int,
    ) -> None:
        self._sessions = sessions
        self._email = email
        self._rules = rules
        self._monthly_limit = monthly_limit

    async def send(self, warning: DueWarning, now: datetime) -> None:
        """Never raises: nobody waits for it. Its logs carry ids and reasons,
        never the address (rules, 16)."""
        try:
            message = await self._claim(warning, now)
            if message is None:
                return
            await self._email.send(message)
        except EmailError as error:
            # Claimed already: no second email.
            _log_failure(warning, str(error))
            return
        except Exception as error:
            # A bug or the database: caught here, so nothing above reports it.
            _log_failure(warning, type(error).__name__)
            report_unexpected(error)
            return
        logger.info(
            "limit_warning_sent business_id=%s level=%s", warning.business_id, warning.level
        )

    async def _claim(self, warning: DueWarning, now: datetime) -> EmailMessage | None:
        """The email, once its warning is claimed; None with nobody to send
        it to, or once another run claimed it."""
        async with self._sessions() as session:
            await bind_business(session, warning.business_id)
            billing = BillingService(session, self._rules)
            contact = await billing.contact(warning.owner_user_id)
            if contact is None:
                # Not claimed: once the owner's email is stored, a later
                # question sends it.
                logger.info(
                    "limit_warning_skipped business_id=%s level=%s reason=no_email",
                    warning.business_id,
                    warning.level,
                )
                return None
            access = await billing.access_for(warning.owner_user_id, now)
            is_claimed = await repository.claim_limit_warning(
                session,
                warning.business_id,
                warning.period,
                level=warning.level,
                limit=self._monthly_limit,
                now=now,
            )
            await session.commit()
        if not is_claimed:
            return None
        return limit_warning_message(
            contact.locale,
            warning.level,
            to=contact.email,
            limit=self._monthly_limit,
            period_end=PeriodEnd(at=warning.period.end, renews=not access.ends_with_its_period),
            idempotency_key=(
                f"limit-warning/{warning.business_id}/{warning.period.start.isoformat()}"
                f"/{warning.level}"
            ),
        )


def limit_warning_message(
    locale: Locale,
    level: LimitLevel,
    *,
    to: str,
    limit: int,
    period_end: PeriodEnd,
    idempotency_key: str,
) -> EmailMessage:
    email = render_limit_warning(locale, level, limit=limit, period_end=period_end)
    return EmailMessage(
        to=to,
        subject=email.subject,
        text=email.text,
        html=email.html,
        idempotency_key=idempotency_key,
    )


async def send_test_warnings(
    email: EmailSender, to: str, *, limit: int, period_end: PeriodEnd, run_id: str
) -> int:
    """Both warnings in both languages to one address, for review: no
    business, no marker. run_id keeps each test from being taken for the
    last one. How many went."""
    locales: tuple[Locale, ...] = ("es", "en")
    levels: tuple[LimitLevel, ...] = ("near", "reached")
    for locale in locales:
        for level in levels:
            await email.send(
                limit_warning_message(
                    locale,
                    level,
                    to=to,
                    limit=limit,
                    period_end=period_end,
                    idempotency_key=f"limit-warning-test/{run_id}/{locale}/{level}",
                )
            )
    logger.info("limit_warning_test sent=%s", len(locales) * len(levels))
    return len(locales) * len(levels)


def _log_failure(warning: DueWarning, reason: str) -> None:
    logger.warning(
        "limit_warning_failed business_id=%s level=%s reason=%s",
        warning.business_id,
        warning.level,
        reason,
    )
