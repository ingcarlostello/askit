"""Sets the address of a business's public link, askit.site/c/<address>, and
turns the link on or off (plan, 8.2). A link starts off.

Run it as the owner role, once the account's first dashboard visit created its
business. A link answers only while it's on, its business has a name, and its
owner has access (comp, or a subscription; plan, 8.4):

    uv run --env-file .env python scripts/set_public_link.py \\
        --owner-user-id user_xxx --slug la-esquina
    uv run --env-file .env python scripts/set_public_link.py \\
        --owner-user-id user_xxx --enable
    uv run --env-file .env python scripts/set_public_link.py \\
        --owner-user-id user_xxx --disable

A reserved address, like Askit's own help assistant's (/c/help), also needs
--allow-reserved. It reads MIGRATIONS_DATABASE_URL: the app role can change
neither the address nor the link.
"""

import argparse
import asyncio
import sys

from askit_api.channels.publishing import (
    LinkChange,
    LinkRefusal,
    LinkRefusedError,
    LinkState,
    set_public_link,
)
from askit_api.core.config import MigrationSettings
from askit_api.core.db import create_engine

REFUSALS: dict[LinkRefusal, str] = {
    "no_business": "That account has no business yet: open its dashboard once, then try again.",
    "demo_business": "That business is a demo business, which never gets a link.",
    "format": "--slug: 3 to 40 lowercase letters and digits, words joined by single dashes.",
    "reserved": "--slug: that address is reserved for Askit; add --allow-reserved for Askit's own.",
    "demo_slug": "--slug: a demo business uses that address.",
    "taken": "--slug: another business's link has that address.",
    "retired": "--slug: a deleted business had that address in the last 12 months.",
    "no_address": "The link needs an address before it can be on: add --slug.",
}


async def apply(owner_url: str, owner_user_id: str, change: LinkChange) -> LinkState:
    engine = create_engine(owner_url)
    try:
        async with engine.begin() as connection:
            return await set_public_link(connection, owner_user_id, change)
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(description="Sets a business's public link.")
    parser.add_argument("--owner-user-id", required=True, help="the account's Clerk user id")
    parser.add_argument("--slug", help="its address, as in askit.site/c/la-esquina")
    parser.add_argument("--allow-reserved", action="store_true", help="for Askit's own business")
    switch = parser.add_mutually_exclusive_group()
    switch.add_argument("--enable", action="store_true", help="turns the link on")
    switch.add_argument("--disable", action="store_true", help="turns the link off")
    args = parser.parse_args()
    is_enabled: bool | None = None
    if args.enable or args.disable:
        is_enabled = args.enable
    if args.slug is None and is_enabled is None:
        parser.error("say what to change: --slug, --enable or --disable")

    change = LinkChange(slug=args.slug, is_enabled=is_enabled, allow_reserved=args.allow_reserved)
    owner_url = MigrationSettings().migrations_database_url
    try:
        state = asyncio.run(apply(owner_url, args.owner_user_id, change))
    except LinkRefusedError as refused:
        sys.exit(REFUSALS[refused.reason])
    print(
        f"Business {state.business_id}: /c/{state.slug or '(no address)'},"
        f" link {'on' if state.is_enabled else 'off'}."
    )
    if state.is_enabled and not state.has_name:
        print("It has no name yet: the link says the chat isn't available until it has one.")


if __name__ == "__main__":
    main()
