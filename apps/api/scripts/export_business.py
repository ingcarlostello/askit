"""Exports an account's data as one ZIP, for a Ley 1581 request made by email
(plan, 8.4d2): the same ZIP the owner downloads from Account (8.7d).

    uv run --env-file .env python scripts/export_business.py --owner-user-id user_xxx --locale es

The ZIP lands in exports/ (git-ignored): send it to the person, then delete
it. It reads the bucket from the env file and MIGRATIONS_DATABASE_URL, as the
owner role. It prints the file's name and size only.
"""

import argparse
import asyncio
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Final, get_args

from askit_api.account.service import AccountExport, ExportSources, export_account
from askit_api.assistant.service import AssistantService
from askit_api.billing.service import BillingRules, BillingService
from askit_api.businesses.service import BusinessService
from askit_api.conversations.service import ConversationsService
from askit_api.core.config import MigrationSettings, Settings
from askit_api.core.db import create_engine, create_session_factory
from askit_api.core.i18n import Locale
from askit_api.documents.constants import BYTES_PER_MB
from askit_api.documents.service import DocumentsService
from askit_api.storage.r2 import R2Storage
from askit_api.uncovered.service import UncoveredService
from askit_api.widget.service import WidgetService

EXPORTS: Final = Path(__file__).resolve().parents[1] / "exports"


async def export(
    owner_url: str, settings: Settings, owner_user_id: str, locale: Locale
) -> AccountExport:
    storage = R2Storage(
        account_id=settings.r2_account_id,
        access_key_id=settings.r2_access_key_id.get_secret_value(),
        secret_access_key=settings.r2_secret_access_key.get_secret_value(),
        bucket=settings.r2_bucket,
    )
    engine = create_engine(owner_url)
    try:
        async with create_session_factory(engine)() as session:
            documents = DocumentsService(session, storage, settings.max_storage_mb * BYTES_PER_MB)
            assistant = AssistantService(session)
            sources = ExportSources(
                session=session,
                billing=BillingService(session, BillingRules.from_settings(settings)),
                businesses=BusinessService(session),
                assistant=assistant,
                widget=WidgetService(session, assistant=assistant, allow_local_origins=False),
                documents=documents,
                conversations=ConversationsService(session),
                uncovered=UncoveredService(session, documents),
            )
            return await export_account(sources, owner_user_id, locale, datetime.now(UTC))
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(description="Exports an account's data (Ley 1581).")
    parser.add_argument("--owner-user-id", required=True, help="the account's Clerk user id")
    parser.add_argument(
        "--locale", choices=get_args(Locale.__value__), required=True, help="the ZIP's language"
    )
    args = parser.parse_args()

    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    path = EXPORTS / f"askit-{args.owner_user_id}-{stamp}.zip"
    result = asyncio.run(
        export(
            MigrationSettings().migrations_database_url, Settings(), args.owner_user_id, args.locale
        )
    )
    EXPORTS.mkdir(exist_ok=True)
    if path.exists():
        sys.exit(f"{path.name} already exists: try again in a second.")
    path.write_bytes(result.data)
    print(f"Wrote exports/{path.name} ({len(result.data):,} bytes). Send it, then delete it.")


if __name__ == "__main__":
    main()
