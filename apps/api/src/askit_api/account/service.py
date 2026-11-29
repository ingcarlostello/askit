import asyncio
import logging
import math
from dataclasses import asdict, dataclass
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.account.constants import CONTACT_EMAIL
from askit_api.account.export import AccountData, BusinessData, export_files, zip_of
from askit_api.account.export_texts import EXPORT_TEXTS, ExportTexts
from askit_api.account.schemas import AccountOut, PreferencesIn
from askit_api.assistant.service import AssistantService
from askit_api.billing.helpers import AccountPreferences
from askit_api.billing.service import BillingService
from askit_api.businesses.models import Business
from askit_api.businesses.service import BusinessService
from askit_api.conversations.service import ConversationsService
from askit_api.core.db import bind_business
from askit_api.core.errors import RateLimitedError
from askit_api.core.i18n import Locale
from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.demo.service import daily_counts
from askit_api.documents.service import DocumentsService
from askit_api.uncovered.service import UncoveredService
from askit_api.widget.service import WidgetService

logger = logging.getLogger(__name__)


class AccountService:
    """Account (plan, 8.7). The account's settings live on billing's accounts
    row, so they're read and kept through billing's service (rules, 16)."""

    def __init__(self, billing: BillingService) -> None:
        self._billing = billing

    async def account(self, user_id: str) -> AccountOut:
        return _account_out(await self._billing.preferences(user_id))

    async def save_preferences(self, user_id: str, preferences: PreferencesIn) -> AccountOut:
        saved = AccountPreferences(
            locale=preferences.locale,
            time_zone=preferences.time_zone,
            theme=preferences.theme,
            card_shadow=preferences.card_shadow,
        )
        await self._billing.save_preferences(user_id, saved)
        return _account_out(saved)


def _account_out(preferences: AccountPreferences) -> AccountOut:
    return AccountOut(**asdict(preferences))


@dataclass(frozen=True)
class ExportSources:
    """The services the export reads, each its own package's tables (rules,
    16), all on one session."""

    session: AsyncSession
    billing: BillingService
    businesses: BusinessService
    assistant: AssistantService
    widget: WidgetService
    documents: DocumentsService
    conversations: ConversationsService
    uncovered: UncoveredService


@dataclass(frozen=True)
class AccountExport:
    file_name: str
    data: bytes


class AccountExporter:
    """ "Download my data" (design 2j): the export, at most EXPORTS_PER_HOUR an
    hour per account. Raises RateLimitedError past it."""

    def __init__(self, sources: ExportSources, rate_limiter: SlidingWindowRateLimiter) -> None:
        self._sources = sources
        self._rate_limiter = rate_limiter

    async def export(self, user_id: str, locale: Locale, now: datetime) -> AccountExport:
        decision = self._rate_limiter.hit(user_id, now)
        if not decision.is_allowed:
            raise RateLimitedError(math.ceil(decision.retry_after.total_seconds()))
        return await export_account(self._sources, user_id, locale, now)


async def export_account(
    sources: ExportSources, user_id: str, locale: Locale, now: datetime
) -> AccountExport:
    """Everything Askit keeps of the account and its business, originals
    included, as one ZIP in the person's language (plan, 8.7d; Ley 1581).
    scripts/export_business.py calls it too, as the owner role."""
    record = await sources.billing.account_record(user_id)
    business = await sources.businesses.find_for_owner(user_id)
    data = AccountData(
        account=record.account,
        subscriptions=record.subscriptions,
        demo_counts=await daily_counts(sources.session, user_id),
        business=None if business is None else await _business_data(sources, business),
    )
    texts = EXPORT_TEXTS[locale]
    # Up to 10 MB of originals to compress: in a worker thread (rules, 5).
    archive = await asyncio.to_thread(_archive, data, texts, now)
    logger.info("account_exported has_business=%s bytes=%s", business is not None, len(archive))
    return AccountExport(file_name=texts.archive_name.format(date=f"{now:%Y-%m-%d}"), data=archive)


async def _business_data(sources: ExportSources, business: Business) -> BusinessData:
    # Bound first, so Row-Level Security shows only this business's rows.
    await bind_business(sources.session, business.id)
    documents = (await sources.documents.list(business.id)).documents
    return BusinessData(
        business=business,
        assistant=await sources.assistant.settings(business.id),
        channels=await sources.widget.get(business),
        logo=await sources.widget.logo(business),
        documents=documents,
        originals={
            document.id: await sources.documents.original(business.id, document.id)
            for document in documents
        },
        passages=await sources.documents.passages(business.id),
        messages=await sources.conversations.all_messages(business.id),
        uncovered=await sources.uncovered.all_questions(business.id),
    )


def _archive(data: AccountData, texts: ExportTexts, now: datetime) -> bytes:
    return zip_of(export_files(data, texts, exported_at=now, contact_email=CONTACT_EMAIL))
