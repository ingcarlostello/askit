"""Sends the 80 % and 100 % warnings (plan, 8.6b) to one address, for review:
both levels in Spanish and English, with the real texts and no business or
marker touched.

    uv run --env-file .env python scripts/send_limit_warning.py --test-to you@example.com
    uv run --env-file .env python scripts/send_limit_warning.py --test-to you@example.com --ending

The reset in the emails is the next first of the month in UTC, as a comp
account's; --ending sends the texts of a plan canceled for its period's end.
In production, run it from the API's container (Railway > the service >
Console), which has the API's variables, RESEND_API_KEY among them.
"""

import argparse
import asyncio
from datetime import UTC, datetime
from uuid import uuid4

import httpx

from askit_api.core.config import Settings
from askit_api.core.logging import configure_logging
from askit_api.email.limit_warning import PeriodEnd
from askit_api.email.resend import ResendEmailSender
from askit_api.limits.helpers import utc_month
from askit_api.limits.warnings import send_test_warnings


async def run(args: argparse.Namespace) -> str:
    settings = Settings()
    if settings.resend_api_key is None:
        return "RESEND_API_KEY isn't set: nothing sent."
    period = utc_month(datetime.now(UTC))
    async with httpx.AsyncClient() as http:
        sender = ResendEmailSender(
            http, api_key=settings.resend_api_key.get_secret_value(), sender=settings.email_from
        )
        sent = await send_test_warnings(
            sender,
            args.test_to,
            limit=settings.monthly_question_limit,
            period_end=PeriodEnd(at=period.end, renews=not args.ending),
            run_id=uuid4().hex,
        )
    return f"Sent {sent} test warnings: 80 % and 100 %, in Spanish and English."


def main() -> None:
    parser = argparse.ArgumentParser(description="Sends the limit warnings to one address.")
    parser.add_argument("--test-to", metavar="ADDRESS", required=True, help="where to send them")
    parser.add_argument(
        "--ending", action="store_true", help="the texts of a plan that ends with its period"
    )
    args = parser.parse_args()
    if "@" not in args.test_to:
        parser.error("--test-to: an email address")

    configure_logging()
    print(asyncio.run(run(args)))


if __name__ == "__main__":
    main()
