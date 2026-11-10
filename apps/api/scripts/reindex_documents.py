"""Builds every ready document's passages again from its original in R2, for
when the chunking or the embeddings model changes (rules, 16).

Run it by hand, once per environment, with the app's variables:

    uv run --env-file .env python scripts/reindex_documents.py

It works on the DATABASE_URL and the bucket of that env file, and each document
goes through Voyage again. A document keeps answering with its old passages
until the new ones replace them. It prints only counts.
"""

import asyncio
import logging
import sys
from uuid import UUID

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from askit_api.businesses.models import Business
from askit_api.core.config import Settings
from askit_api.core.db import create_engine, create_session_factory
from askit_api.documents.constants import EMBEDDING_DIMENSIONS
from askit_api.documents.processing import DocumentProcessor
from askit_api.embeddings.voyage import VoyageEmbeddings
from askit_api.storage.r2 import R2Storage


async def reindex_all(settings: Settings) -> tuple[int, int]:
    """How many businesses and documents it went through."""
    engine = create_engine(settings.database_url)
    sessions = create_session_factory(engine)
    async with httpx.AsyncClient() as http_client:
        processor = DocumentProcessor(
            sessions,
            R2Storage(
                account_id=settings.r2_account_id,
                access_key_id=settings.r2_access_key_id.get_secret_value(),
                secret_access_key=settings.r2_secret_access_key.get_secret_value(),
                bucket=settings.r2_bucket,
            ),
            VoyageEmbeddings(
                http_client,
                api_key=settings.voyage_api_key.get_secret_value(),
                dimensions=EMBEDDING_DIMENSIONS,
            ),
        )
        business_ids = await _business_ids(sessions)
        documents = [await processor.reindex(business_id) for business_id in business_ids]
    await engine.dispose()
    return len(business_ids), sum(documents)


async def _business_ids(sessions: async_sessionmaker[AsyncSession]) -> list[UUID]:
    async with sessions() as session:
        return list((await session.scalars(select(Business.id))).all())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    businesses, documents = asyncio.run(reindex_all(Settings()))
    sys.stdout.write(f"businesses={businesses} documents={documents}\n")
