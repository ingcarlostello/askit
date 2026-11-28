"""Records the refusals asked before 8.5 as uncovered questions (plan, 8.5a3):
those refused on a business's link, its widget and, for a demo business, the
demo, that no uncovered question holds yet.

Run it by hand, once per environment, after migration 0013, with the app's
variables:

    uv run --env-file .env python scripts/backfill_uncovered_questions.py --dry-run
    uv run --env-file .env python scripts/backfill_uncovered_questions.py

--dry-run only counts: no call to Voyage and no write. Otherwise each question
goes through Voyage again, in batches, since its vector was never kept, and
joins its group the way a new refusal does. A refusal already recorded is
skipped, so it can run again; one that fails is counted and left for the next
run. It prints only counts.
"""

import argparse
import asyncio
import logging
import sys

import httpx

from askit_api.core.config import Settings
from askit_api.core.db import create_engine, create_session_factory
from askit_api.documents.constants import EMBEDDING_DIMENSIONS
from askit_api.embeddings.voyage import VoyageEmbeddings
from askit_api.uncovered.backfill import BackfillCounts, backfill


async def run(settings: Settings, *, dry_run: bool) -> BackfillCounts:
    engine = create_engine(settings.database_url)
    try:
        async with httpx.AsyncClient() as http_client:
            embeddings = VoyageEmbeddings(
                http_client,
                api_key=settings.voyage_api_key.get_secret_value(),
                dimensions=EMBEDDING_DIMENSIONS,
            )
            return await backfill(create_session_factory(engine), embeddings, dry_run=dry_run)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Records the refusals asked before 8.5.")
    parser.add_argument(
        "--dry-run", action="store_true", help="only count: no call to Voyage, no write"
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    counts = asyncio.run(run(Settings(), dry_run=args.dry_run))
    sys.stdout.write(
        f"dry_run={args.dry_run} businesses={counts.businesses} refusals={counts.refusals}"
        f" recorded={counts.recorded} new_groups={counts.new_groups} failed={counts.failed}\n"
    )
