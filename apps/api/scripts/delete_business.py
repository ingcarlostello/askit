"""Deletes a business's data, in the deletion core's order (plan, 8.4d; ADR
0010): its originals in R2 first, then its rows in one commit, with its link's
address retired for 12 months. A failure leaves the rows: run it again.

One account, on a Ley 1581 request; --with-account also deletes its billing
and demo rows and writes its tombstone:

    uv run --env-file .env python scripts/delete_business.py --owner-user-id user_xxx
    uv run --env-file .env python scripts/delete_business.py \\
        --owner-user-id user_xxx --with-account

Every week: the businesses whose plan ended more than 30 days ago, never with
their accounts, so a returning customer can pay again. --apply deletes them
and forgets the tombstones older than 30 days:

    uv run --env-file .env python scripts/delete_business.py --list-ended
    uv run --env-file .env python scripts/delete_business.py --list-ended --apply

It reads the app's variables (the bucket, DASHBOARD_OWNER_IDS, Polar's
product) and MIGRATIONS_DATABASE_URL: until 8.7, only the owner role deletes.
"""

import argparse
import asyncio
import sys
from datetime import UTC, datetime

from askit_api.billing import repository as billing_repository
from askit_api.billing.constants import DATA_KEPT_FOR
from askit_api.billing.service import BillingRules, BillingService
from askit_api.businesses.service import (
    DemoBusinessError,
    delete_owner_data,
    list_ended_owners,
)
from askit_api.core.config import MigrationSettings, Settings
from askit_api.core.db import create_engine, create_session_factory
from askit_api.storage.r2 import R2Storage

MANUAL_STEPS = """Left by hand, for {owner}:
  - Polar: delete the customer whose external id is {owner} (Customers).
  - Clerk: delete the user {owner} (Users).
  - DASHBOARD_OWNER_IDS: take {owner} off it, in Railway, if it's there."""


def storage(settings: Settings) -> R2Storage:
    return R2Storage(
        account_id=settings.r2_account_id,
        access_key_id=settings.r2_access_key_id.get_secret_value(),
        secret_access_key=settings.r2_secret_access_key.get_secret_value(),
        bucket=settings.r2_bucket,
    )


async def delete_one(owner_url: str, settings: Settings, owner: str, *, with_account: bool) -> None:
    engine = create_engine(owner_url)
    try:
        async with create_session_factory(engine)() as session:
            deletion = await delete_owner_data(
                session, storage(settings), owner, with_account=with_account, now=datetime.now(UTC)
            )
    finally:
        await engine.dispose()
    if deletion.business_id is None:
        print(f"{owner} had no business.")
    else:
        slug = deletion.retired_slug
        address = "no link address" if slug is None else f"/c/{slug} retired for 12 months"
        print(
            f"Business {deletion.business_id} deleted: {deletion.originals} originals, {address}."
        )
    if with_account:
        print("Account rows deleted and its tombstone written.")
        print(MANUAL_STEPS.format(owner=owner))


async def ended(owner_url: str, settings: Settings, *, apply: bool) -> None:
    now = datetime.now(UTC)
    engine = create_engine(owner_url)
    try:
        sessions = create_session_factory(engine)
        async with sessions() as session:
            billing = BillingService(session, BillingRules.from_settings(settings))
            owners = await list_ended_owners(session, billing, now)
        print(f"{len(owners)} businesses whose plan ended more than 30 days ago.")
        for owner in owners:
            print(f"  {owner}")
            if apply:
                async with sessions() as session:
                    await delete_owner_data(
                        session, storage(settings), owner, with_account=False, now=now
                    )
        if apply:
            async with sessions() as session:
                purged = await billing_repository.purge_tombstones(session, now - DATA_KEPT_FOR)
                await session.commit()
            print(f"Deleted them; {purged} tombstones older than 30 days forgotten.")
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(description="Deletes businesses' data (Ley 1581).")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--owner-user-id", help="the account's Clerk user id")
    target.add_argument(
        "--list-ended", action="store_true", help="businesses whose plan ended over 30 days ago"
    )
    parser.add_argument("--with-account", action="store_true", help="also the account's rows")
    parser.add_argument("--apply", action="store_true", help="with --list-ended: delete them")
    args = parser.parse_args()
    if args.list_ended and args.with_account:
        parser.error("--list-ended never deletes accounts: a returning customer can pay again")
    if args.apply and not args.list_ended:
        parser.error("--apply goes with --list-ended")

    settings = Settings()
    owner_url = MigrationSettings().migrations_database_url
    try:
        if args.list_ended:
            asyncio.run(ended(owner_url, settings, apply=args.apply))
        else:
            asyncio.run(
                delete_one(owner_url, settings, args.owner_user_id, with_account=args.with_account)
            )
    except DemoBusinessError:
        sys.exit("That's a demo business: take its mark off first (set_demo_business.py --clear).")


if __name__ == "__main__":
    main()
