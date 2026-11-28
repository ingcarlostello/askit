"""The 80 % and 100 % warnings' background run (plan, 8.6b), as askit_app with
Row-Level Security: claimed before the email goes, at most once per level and
period, in the owner's language; a failure never raises."""

import logging
from datetime import UTC, datetime
from uuid import UUID

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.billing.service import BillingRules
from askit_api.email.base import EmailError
from askit_api.email.limit_warning import LIMIT_WARNING
from askit_api.limits.helpers import LimitLevel, Period
from askit_api.limits.warnings import DueWarning, LimitWarningSender
from tests.billing.seed import PERIOD_END, PERIOD_START, seed_subscription
from tests.conftest import FakeEmail, make_settings
from tests.uncovered.seed import add_business
from tests.usage.seed import set_month_count

pytestmark = pytest.mark.db

NOW = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)
NOVEMBER = Period(datetime(2026, 11, 1, tzinfo=UTC), datetime(2026, 12, 1, tzinfo=UTC))
LIMIT = 5
OWNER = "user_owner_a"
ADDRESS = "dueno@example.com"


async def seed(
    db_engine: AsyncEngine,
    *,
    questions: int,
    owner: str = OWNER,
    period: Period = NOVEMBER,
    email: str | None = ADDRESS,
    locale: str | None = "es",
) -> UUID:
    async with db_engine.begin() as connection:
        business = await add_business(connection, owner)
        await set_month_count(connection, business, period, questions)
        await connection.execute(
            text("INSERT INTO accounts (user_id, email, locale) VALUES (:user, :email, :locale)"),
            {"user": owner, "email": email, "locale": locale},
        )
    return business


async def markers(db_engine: AsyncEngine) -> tuple[object, object]:
    async with db_engine.connect() as connection:
        row = (
            await connection.execute(
                text(
                    "SELECT limit_80_notified_at, limit_100_notified_at"
                    " FROM monthly_question_counts"
                )
            )
        ).one()
    return row[0], row[1]


def warning_sender(
    sessions: async_sessionmaker[AsyncSession], email: FakeEmail
) -> LimitWarningSender:
    return LimitWarningSender(
        sessions, email, rules=BillingRules.from_settings(make_settings()), monthly_limit=LIMIT
    )


def due(business: UUID, level: LimitLevel) -> DueWarning:
    """A warning of the comp owner's November."""
    return DueWarning(business, OWNER, NOVEMBER, level)


async def test_claims_the_warning_and_emails_the_owner_once_in_their_language(
    db_engine: AsyncEngine, app_sessions: async_sessionmaker[AsyncSession]
) -> None:
    business = await seed(db_engine, questions=4)
    email = FakeEmail()
    sender = warning_sender(app_sessions, email)

    # Two questions at once found the marker empty: one email.
    await sender.send(due(business, "near"), NOW)
    await sender.send(due(business, "near"), NOW)

    assert [(message.to, message.subject) for message in email.sent] == [
        (ADDRESS, LIMIT_WARNING["es"].near.subject)
    ]
    assert email.sent[0].idempotency_key == (
        f"limit-warning/{business}/2026-11-01T00:00:00+00:00/near"
    )
    assert await markers(db_engine) == (NOW, None)


async def test_without_a_stored_email_nothing_goes_and_nothing_is_claimed(
    db_engine: AsyncEngine, app_sessions: async_sessionmaker[AsyncSession]
) -> None:
    business = await seed(db_engine, questions=LIMIT, email=None)
    email = FakeEmail()

    await warning_sender(app_sessions, email).send(due(business, "reached"), NOW)

    assert email.sent == []
    # Once the owner's email is stored, a later question sends it.
    assert await markers(db_engine) == (None, None)


async def test_a_count_given_back_under_the_level_claims_nothing(
    db_engine: AsyncEngine, app_sessions: async_sessionmaker[AsyncSession]
) -> None:
    business = await seed(db_engine, questions=3)
    email = FakeEmail()

    await warning_sender(app_sessions, email).send(due(business, "near"), NOW)

    assert (email.sent, await markers(db_engine)) == ([], (None, None))


async def test_an_email_resend_refuses_stays_claimed_and_its_log_names_no_address(
    db_engine: AsyncEngine,
    app_sessions: async_sessionmaker[AsyncSession],
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Migrating the test database runs Alembic's fileConfig in this process,
    # which disables every logger that already exists, this one included.
    monkeypatch.setattr(logging.getLogger("askit_api.limits.warnings"), "disabled", False)
    caplog.set_level(logging.INFO)
    business = await seed(db_engine, questions=LIMIT)
    email = FakeEmail()
    email.error = EmailError("status 422")

    await warning_sender(app_sessions, email).send(due(business, "reached"), NOW)

    # At most one email: the dashboard's notice remains.
    assert await markers(db_engine) == (None, NOW)
    assert f"limit_warning_failed business_id={business} level=reached reason=status 422" in (
        caplog.text
    )
    assert ADDRESS not in caplog.text


async def test_an_account_without_a_language_gets_english(
    db_engine: AsyncEngine, app_sessions: async_sessionmaker[AsyncSession]
) -> None:
    business = await seed(db_engine, questions=LIMIT, locale=None)
    email = FakeEmail()

    await warning_sender(app_sessions, email).send(due(business, "reached"), NOW)

    assert [message.subject for message in email.sent] == [
        "Your assistant reached its 5 questions for this period"
    ]


async def test_a_plan_canceled_for_its_end_says_so_instead_of_a_reset(
    db_engine: AsyncEngine, app_sessions: async_sessionmaker[AsyncSession]
) -> None:
    async with db_engine.begin() as connection:
        await seed_subscription(connection, "user_buyer")
        await connection.execute(
            text(
                "UPDATE subscriptions SET cancel_at_period_end = true, canceled_at = :now,"
                " ends_at = :end"
            ),
            {"now": NOW, "end": PERIOD_END},
        )
    polar_period = Period(PERIOD_START, PERIOD_END)
    business = await seed(db_engine, questions=LIMIT, owner="user_buyer", period=polar_period)
    email = FakeEmail()

    await warning_sender(app_sessions, email).send(
        DueWarning(business, "user_buyer", polar_period, "reached"), NOW
    )

    [message] = email.sent
    assert "Hasta el 10 de diciembre (UTC), cuando termina tu plan," in message.text
    assert "vuelve a cero" not in message.text
