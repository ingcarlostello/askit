"""Records the refusals asked before 8.5 as uncovered questions (plan, 8.5a3),
the way the recorder takes a new one: run by hand, once per environment
(scripts/backfill_uncovered_questions.py)."""

import logging
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from askit_api.businesses.models import Business
from askit_api.conversations.helpers import refusal_kind
from askit_api.core.db import bind_business
from askit_api.embeddings.base import EmbeddingProvider
from askit_api.uncovered import repository
from askit_api.uncovered.service import Refusal, UncoveredRecorder

logger = logging.getLogger(__name__)


@dataclass
class BackfillCounts:
    # Businesses with refusals to record, and those refusals.
    businesses: int = 0
    refusals: int = 0
    recorded: int = 0
    new_groups: int = 0
    # Left for the next run.
    failed: int = 0


async def backfill(
    sessions: async_sessionmaker[AsyncSession],
    embeddings: EmbeddingProvider,
    *,
    dry_run: bool,
) -> BackfillCounts:
    """Each business's refusals that no uncovered question holds yet, oldest
    first. A dry run only counts: no call to Voyage, no write. Their questions
    go through Voyage again, since their vectors were never kept. One that fails
    is counted and left for the next run, which skips those already recorded.
    Raises EmbeddingError if Voyage fails."""
    counts = BackfillCounts()
    async with sessions() as session:
        business_ids = list((await session.scalars(select(Business.id))).all())
    for business_id in business_ids:
        async with sessions() as session:
            await bind_business(session, business_id)
            refusals = await repository.list_unrecorded_refusals(session, business_id)
            if not refusals:
                continue
            counts.businesses += 1
            counts.refusals += len(refusals)
            if not dry_run:
                await _record_all(session, business_id, refusals, embeddings, counts)
    return counts


async def _record_all(
    session: AsyncSession,
    business_id: UUID,
    refusals: list[repository.PastRefusal],
    embeddings: EmbeddingProvider,
    counts: BackfillCounts,
) -> None:
    vectors = await embeddings.embed_queries([refusal.question for refusal in refusals])
    recorder = UncoveredRecorder(session)
    for past, vector in zip(refusals, vectors, strict=True):
        kind = refusal_kind(past.refusal_reason)
        if past.refusal_reason is None or kind is None:
            continue
        refusal = Refusal(
            message_id=past.message_id,
            embedding=vector,
            embedding_model=embeddings.model,
            kind=kind,
            reason=past.refusal_reason,
            language=past.language,
            channel=past.channel,
        )
        try:
            _, is_new = await recorder.record_refusal(business_id, refusal)
        except Exception as error:
            # Counted and left for the next run; the others go on.
            logger.warning("uncovered_backfill_failed reason=%s", type(error).__name__)
            await session.rollback()
            counts.failed += 1
            continue
        counts.recorded += 1
        counts.new_groups += is_new
