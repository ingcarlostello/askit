"""Sends the waitlist's launch email (plan, 7k): once per person, in the
language they signed up in, the day the demo opens.

It runs as the owner role, the only one that can mark an entry as sent:

    uv run --env-file .env python scripts/send_launch_email.py --dry-run
    uv run --env-file .env python scripts/send_launch_email.py --test-to you@example.com
    uv run --env-file .env python scripts/send_launch_email.py --send

--dry-run counts who is left, per language, and sends nothing. --test-to sends
both languages to one address and leaves the waitlist alone. --send sends to
whoever hasn't had it, oldest first, up to --limit (Resend's free plan sends
100 a day); run it again to go on, it skips whoever already has it.

It reads MIGRATIONS_DATABASE_URL and, to send, RESEND_API_KEY,
DEMO_QUESTIONS_PER_DAY and EMAIL_FROM (optional).
"""

import argparse
import asyncio
from datetime import UTC, datetime
from uuid import uuid4

import httpx

from askit_api.core.config import LaunchEmailSettings, MigrationSettings
from askit_api.core.db import create_engine, create_session_factory
from askit_api.core.logging import configure_logging
from askit_api.email.resend import ResendEmailSender
from askit_api.waitlist.service import LaunchEmailService, pending_launch_emails

# Resend's free plan sends at most this many emails a day.
DEFAULT_LIMIT = 100


def describe(pending: dict[str, int]) -> str:
    if not pending:
        return "nobody"
    by_language = ", ".join(f"{locale} {count}" for locale, count in sorted(pending.items()))
    return f"{sum(pending.values())} ({by_language})"


async def run(args: argparse.Namespace) -> str:
    engine = create_engine(MigrationSettings().migrations_database_url)
    sessions = create_session_factory(engine)
    try:
        async with sessions() as session:
            if args.dry_run:
                return f"Left to send: {describe(await pending_launch_emails(session))}."
            settings = LaunchEmailSettings()
            async with httpx.AsyncClient() as http:
                sender = ResendEmailSender(
                    http,
                    api_key=settings.resend_api_key.get_secret_value(),
                    sender=settings.email_from,
                )
                service = LaunchEmailService(
                    session, sender, questions_per_day=settings.demo_questions_per_day
                )
                if args.test_to is not None:
                    await service.send_test(args.test_to, name=args.test_name, run_id=uuid4().hex)
                    return "Sent the test in Spanish and English."
                result = await service.send(datetime.now(UTC), args.limit)
            left = describe(await pending_launch_emails(session))
            return f"Sent {result.sent}, failed {result.failed}. Left to send: {left}."
    finally:
        await engine.dispose()


def positive(value: str) -> int:
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be greater than 0")
    return number


def main() -> None:
    parser = argparse.ArgumentParser(description="Sends the waitlist's launch email.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="count who is left; send nothing")
    mode.add_argument("--test-to", metavar="ADDRESS", help="send both languages to one address")
    mode.add_argument("--send", action="store_true", help="send to whoever hasn't had it")
    parser.add_argument("--test-name", default="Carlos", help="the name the test greets")
    parser.add_argument(
        "--limit", type=positive, default=DEFAULT_LIMIT, help="most emails in one run"
    )
    args = parser.parse_args()
    if args.test_to is not None and "@" not in args.test_to:
        parser.error("--test-to: an email address")

    configure_logging()
    print(asyncio.run(run(args)))


if __name__ == "__main__":
    main()
