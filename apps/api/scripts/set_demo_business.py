"""Marks a business as a demo business, which anyone signed in can ask (plan,
Phase 7), or takes the mark off.

The demo business is a normal business of an account of Askit's own (in
production, a second account of the owner's). Run it once per database, as the
owner role, after that account's first dashboard visit created its business;
for that, the account must be in DASHBOARD_OWNER_IDS:

    uv run --env-file .env python scripts/set_demo_business.py \\
        --owner-user-id user_xxx --slug la-terraza
    uv run --env-file .env python scripts/set_demo_business.py \\
        --owner-user-id user_xxx --clear

It reads MIGRATIONS_DATABASE_URL: the app role can't change businesses.
"""

import argparse
import asyncio
import re
import sys

from sqlalchemy import text

from askit_api.businesses.constants import DEMO_SLUG_MAX_LENGTH, DEMO_SLUG_PATTERN
from askit_api.core.config import MigrationSettings
from askit_api.core.db import create_engine


async def set_demo_slug(owner_url: str, owner_user_id: str, slug: str | None) -> str | None:
    """The business's id, or None if that account has no business."""
    engine = create_engine(owner_url)
    async with engine.begin() as connection:
        business_id = await connection.scalar(
            text(
                "UPDATE businesses SET demo_slug = :slug WHERE owner_user_id = :owner RETURNING id"
            ),
            {"slug": slug, "owner": owner_user_id},
        )
    await engine.dispose()
    return None if business_id is None else str(business_id)


def main() -> None:
    parser = argparse.ArgumentParser(description="Marks or unmarks a demo business.")
    parser.add_argument("--owner-user-id", required=True, help="the account's Clerk user id")
    mark = parser.add_mutually_exclusive_group(required=True)
    mark.add_argument("--slug", help="its name in the demo's URL, e.g. la-terraza")
    mark.add_argument("--clear", action="store_true", help="it stops being a demo business")
    args = parser.parse_args()
    if args.slug is not None and (
        len(args.slug) > DEMO_SLUG_MAX_LENGTH or not re.match(DEMO_SLUG_PATTERN, args.slug)
    ):
        parser.error("--slug: lowercase letters and digits, words joined by dashes")

    owner_url = MigrationSettings().migrations_database_url
    business_id = asyncio.run(set_demo_slug(owner_url, args.owner_user_id, args.slug))
    if business_id is None:
        sys.exit("That account has no business yet: open its dashboard once, then run this again.")
    action = "no longer a demo business" if args.clear else f"the demo business '{args.slug}'"
    print(f"Business {business_id} is {action}.")


if __name__ == "__main__":
    main()
