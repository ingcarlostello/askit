"""Billing's tables, which have no business_id: only the billing package
reaches them (rules, 16)."""

from dataclasses import asdict
from datetime import datetime

from sqlalchemy import func, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.billing.helpers import SubscriptionCopy
from askit_api.billing.models import Account, ProcessedWebhookEvent, Subscription
from askit_api.core.i18n import Locale


async def record_delivery(session: AsyncSession, webhook_id: str, event_type: str) -> bool:
    """Records a webhook delivery; False if its webhook-id already was. Two
    deliveries of one id at once: the second waits for the first and gets False."""
    result = await session.execute(
        insert(ProcessedWebhookEvent)
        .values(webhook_id=webhook_id, event_type=event_type)
        .on_conflict_do_nothing(index_elements=[ProcessedWebhookEvent.webhook_id])
        .returning(ProcessedWebhookEvent.webhook_id)
    )
    return result.scalar_one_or_none() is not None


async def save_subscription(session: AsyncSession, copy: SubscriptionCopy) -> bool:
    """Inserts or replaces Askit's copy of a subscription; False if the copy
    kept is newer, so a late delivery never takes a subscription back."""
    values = asdict(copy)
    insertion = insert(Subscription).values(**values)
    result = await session.execute(
        insertion.on_conflict_do_update(
            index_elements=[Subscription.id],
            set_={column: insertion.excluded[column] for column in values if column != "id"},
            where=Subscription.modified_at <= insertion.excluded.modified_at,
        ).returning(Subscription.id)
    )
    return result.scalar_one_or_none() is not None


async def find_latest_subscription(session: AsyncSession, user_id: str) -> SubscriptionCopy | None:
    """The account's newest subscription: Polar allows one at a time, so an
    older one has ended."""
    row = await session.scalar(
        select(Subscription)
        .where(Subscription.user_id == user_id)
        .order_by(Subscription.current_period_start.desc())
        .limit(1)
    )
    if row is None:
        return None
    return SubscriptionCopy(
        **{column: getattr(row, column) for column in SubscriptionCopy.__dataclass_fields__}
    )


async def find_checkout_started_at(session: AsyncSession, user_id: str) -> datetime | None:
    """When the account last started a checkout (8.4c), if it ever did."""
    return await session.scalar(select(Account.consented_at).where(Account.user_id == user_id))


async def save_consent(
    session: AsyncSession, user_id: str, version: str, consented_at: datetime
) -> None:
    """Keeps the account's consent to the Pro texts at a checkout's start: the
    latest one, with its version (Ley 1581)."""
    insertion = insert(Account).values(
        user_id=user_id, consent_version=version, consented_at=consented_at
    )
    await session.execute(
        insertion.on_conflict_do_update(
            index_elements=[Account.user_id],
            set_={
                "consent_version": insertion.excluded.consent_version,
                "consented_at": insertion.excluded.consented_at,
            },
        )
    )


async def save_contact(session: AsyncSession, user_id: str, email: str, locale: Locale) -> None:
    """Keeps the account's current email, and its language the first time
    only (8.4b): from 8.7 the account changes it in Account."""
    insertion = insert(Account).values(user_id=user_id, email=email, locale=locale)
    await session.execute(
        insertion.on_conflict_do_update(
            index_elements=[Account.user_id],
            set_={
                "email": insertion.excluded.email,
                "locale": func.coalesce(Account.locale, insertion.excluded.locale),
            },
            where=or_(
                Account.email.is_distinct_from(insertion.excluded.email),
                Account.locale.is_(None),
            ),
        )
    )
