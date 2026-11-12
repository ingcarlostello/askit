"""The launch email as the script sends it, against the database: once per
person, in their language, picking up where a run stopped (plan, 7k)."""

import logging
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.core.db import create_session_factory
from askit_api.email.base import EmailError, EmailMessage
from askit_api.email.launch import LAUNCH_EMAIL
from askit_api.waitlist.service import LaunchEmailRun, LaunchEmailService, pending_launch_emails

pytestmark = pytest.mark.db

NOW = datetime(2026, 11, 20, 15, 0, tzinfo=UTC)
EARLIER = datetime(2026, 11, 19, 9, 30, tzinfo=UTC)


class FakeSender:
    """Keeps every email it sends; refuses the addresses in failing."""

    def __init__(self, failing: frozenset[str] = frozenset()) -> None:
        self.sent: list[EmailMessage] = []
        self._failing = failing

    async def send(self, message: EmailMessage) -> None:
        if message.to in self._failing:
            raise EmailError("status 422")
        self.sent.append(message)


@pytest.fixture
def owner_sessions(db_engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """As the script runs: the owner role, the only one that marks an entry."""
    return create_session_factory(db_engine)


async def add_entry(
    db_engine: AsyncEngine,
    email: str,
    *,
    locale: str = "es",
    days_ago: int = 1,
    sent_at: datetime | None = None,
) -> None:
    async with db_engine.begin() as connection:
        await connection.execute(
            text(
                "INSERT INTO waitlist_entries"
                " (name, email, locale, consented_at, policy_version, created_at,"
                " launch_email_sent_at)"
                " VALUES (:name, :email, :locale, :created, '2026-11-12', :created, :sent_at)"
            ),
            {
                "name": email.split("@")[0].title(),
                "email": email,
                "locale": locale,
                "created": NOW - timedelta(days=days_ago),
                "sent_at": sent_at,
            },
        )


async def sent_at(db_engine: AsyncEngine) -> dict[str, datetime | None]:
    async with db_engine.connect() as connection:
        rows = await connection.execute(
            text("SELECT email, launch_email_sent_at FROM waitlist_entries")
        )
        return {email: sent for email, sent in rows}


async def run(
    sessions: async_sessionmaker[AsyncSession], sender: FakeSender, *, limit: int = 100
) -> LaunchEmailRun:
    async with sessions() as session:
        return await LaunchEmailService(session, sender, questions_per_day=10).send(NOW, limit)


async def test_sends_once_to_each_entry_in_its_own_language(
    owner_sessions: async_sessionmaker[AsyncSession], db_engine: AsyncEngine
) -> None:
    await add_entry(db_engine, "ana@example.com", locale="es")
    await add_entry(db_engine, "ben@example.com", locale="en")
    await add_entry(db_engine, "carla@example.com", sent_at=EARLIER)
    sender = FakeSender()

    first = await run(owner_sessions, sender)
    second = await run(owner_sessions, sender)

    assert first == LaunchEmailRun(sent=2, failed=0)
    assert second == LaunchEmailRun(sent=0, failed=0)
    subjects = {message.to: message.subject for message in sender.sent}
    assert subjects == {
        "ana@example.com": LAUNCH_EMAIL["es"].subject,
        "ben@example.com": LAUNCH_EMAIL["en"].subject,
    }
    assert len({message.idempotency_key for message in sender.sent}) == 2
    assert await sent_at(db_engine) == {
        "ana@example.com": NOW,
        "ben@example.com": NOW,
        "carla@example.com": EARLIER,
    }


async def test_a_failed_email_stays_pending_and_the_rest_go_on(
    owner_sessions: async_sessionmaker[AsyncSession], db_engine: AsyncEngine
) -> None:
    await add_entry(db_engine, "ana@example.com", days_ago=2)
    await add_entry(db_engine, "ben@example.com", days_ago=1)

    failed_run = await run(owner_sessions, FakeSender(failing=frozenset({"ana@example.com"})))
    retry = FakeSender()
    await run(owner_sessions, retry)

    assert failed_run == LaunchEmailRun(sent=1, failed=1)
    assert [message.to for message in retry.sent] == ["ana@example.com"]
    assert await sent_at(db_engine) == {"ana@example.com": NOW, "ben@example.com": NOW}


async def test_sends_the_oldest_first_up_to_the_limit(
    owner_sessions: async_sessionmaker[AsyncSession], db_engine: AsyncEngine
) -> None:
    await add_entry(db_engine, "newest@example.com", days_ago=1)
    await add_entry(db_engine, "oldest@example.com", days_ago=3)
    await add_entry(db_engine, "middle@example.com", days_ago=2, locale="en")
    sender = FakeSender()

    await run(owner_sessions, sender, limit=2)

    assert [message.to for message in sender.sent] == ["oldest@example.com", "middle@example.com"]
    async with owner_sessions() as session:
        assert await pending_launch_emails(session) == {"es": 1}


async def test_counts_who_is_left_per_language(
    owner_sessions: async_sessionmaker[AsyncSession], db_engine: AsyncEngine
) -> None:
    await add_entry(db_engine, "ana@example.com", locale="es")
    await add_entry(db_engine, "bea@example.com", locale="es")
    await add_entry(db_engine, "ben@example.com", locale="en")
    await add_entry(db_engine, "carla@example.com", locale="en", sent_at=EARLIER)

    async with owner_sessions() as session:
        assert await pending_launch_emails(session) == {"es": 2, "en": 1}


async def test_a_test_send_reaches_one_address_in_both_languages_and_marks_nobody(
    owner_sessions: async_sessionmaker[AsyncSession], db_engine: AsyncEngine
) -> None:
    await add_entry(db_engine, "ana@example.com")
    sender = FakeSender()

    async with owner_sessions() as session:
        await LaunchEmailService(session, sender, questions_per_day=10).send_test(
            "carlos@example.com", name="Carlos", run_id="run1"
        )

    assert [(message.to, message.subject, message.idempotency_key) for message in sender.sent] == [
        ("carlos@example.com", LAUNCH_EMAIL["es"].subject, "launch-email-test/run1/es"),
        ("carlos@example.com", LAUNCH_EMAIL["en"].subject, "launch-email-test/run1/en"),
    ]
    assert await sent_at(db_engine) == {"ana@example.com": None}


async def test_its_logs_carry_no_address_or_name(
    owner_sessions: async_sessionmaker[AsyncSession],
    db_engine: AsyncEngine,
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Migrating the test database runs Alembic's fileConfig in this process,
    # which disables every logger that already exists, this one included.
    monkeypatch.setattr(logging.getLogger("askit_api.waitlist.service"), "disabled", False)
    await add_entry(db_engine, "ana@example.com")
    await add_entry(db_engine, "ben@example.com")
    caplog.set_level(logging.INFO)

    await run(owner_sessions, FakeSender(failing=frozenset({"ana@example.com"})))

    assert "launch_email_failed" in caplog.text
    assert "launch_email_run sent=1 failed=1" in caplog.text
    for private in ("ana@example.com", "ben@example.com", "Ana", "Ben"):
        assert private not in caplog.text
