"""Exports an account's data as one ZIP, for a Ley 1581 access request (plan,
8.4d2), until the owner can download it from Account (8.7d):

    uv run --env-file .env python scripts/export_business.py --owner-user-id user_xxx

The ZIP lands in exports/ (git-ignored): send it to the person, then delete
it. It reads the bucket from the env file and MIGRATIONS_DATABASE_URL: until
8.7, only the owner role exports. It prints the file's name and size only.
"""

import argparse
import asyncio
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from askit_api.businesses.export import export_owner_data
from askit_api.core.config import MigrationSettings, Settings
from askit_api.core.db import create_engine, create_session_factory
from askit_api.storage.r2 import R2Storage

EXPORTS: Final = Path(__file__).resolve().parents[1] / "exports"


async def export(owner_url: str, settings: Settings, owner_user_id: str) -> bytes:
    storage = R2Storage(
        account_id=settings.r2_account_id,
        access_key_id=settings.r2_access_key_id.get_secret_value(),
        secret_access_key=settings.r2_secret_access_key.get_secret_value(),
        bucket=settings.r2_bucket,
    )
    engine = create_engine(owner_url)
    try:
        async with create_session_factory(engine)() as session:
            return await export_owner_data(session, storage, owner_user_id)
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(description="Exports an account's data (Ley 1581).")
    parser.add_argument("--owner-user-id", required=True, help="the account's Clerk user id")
    args = parser.parse_args()

    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    path = EXPORTS / f"askit-{args.owner_user_id}-{stamp}.zip"
    data = asyncio.run(
        export(MigrationSettings().migrations_database_url, Settings(), args.owner_user_id)
    )
    EXPORTS.mkdir(exist_ok=True)
    if path.exists():
        sys.exit(f"{path.name} already exists: try again in a second.")
    path.write_bytes(data)
    print(f"Wrote exports/{path.name} ({len(data):,} bytes). Send it, then delete it.")


if __name__ == "__main__":
    main()
