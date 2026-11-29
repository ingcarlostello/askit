"""Billing's tables, which have no business_id: only the billing package
reaches them (rules, 16)."""

from dataclasses import asdict
from datetime import datetime

from sqlalchemy import delete, exists, func, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.billing.helpers import AccountPreferences, SubscriptionCopy
from askit_api.billing.models import Account, DeletedAccount, ProcessedWebhookEvent, Subscription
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


async def find_account(session: AsyncSession, user_id: str) -> Account | None:
    return await session.get(Account, user_id)


async def list_subscriptions(session: AsyncSession, user_id: str) -> list[Subscription]:
    """Every copy of the account's subscriptions, the oldest first."""
    statement = (
        select(Subscription)
        .where(Subscription.user_id == user_id)
        .order_by(Subscription.current_period_start)
    )
    return list((await session.scalars(statement)).all())


async def is_known_account(session: AsyncSession, user_id: str) -> bool:
    """Whether the account started a checkout through Askit and wasn't
    deleted since: the only accounts whose subscriptions the webhook keeps."""
    known = exists().where(Account.user_id == user_id)
    deleted = exists().where(DeletedAccount.user_id == user_id)
    return await session.scalar(select(known & ~deleted)) is True


async def is_deleted_account(session: AsyncSession, user_id: str) -> bool:
    """Whether the account was deleted with its data and its tombstone stays."""
    deleted = exists().where(DeletedAccount.user_id == user_id)
    return await session.scalar(select(deleted)) is True


async def save_preferences(
    session: AsyncSession, user_id: str, preferences: AccountPreferences
) -> None:
    """Keeps the account's settings from Account (plan, 8.7). A comp account
    whose session carries no email may have no row yet: it gets one."""
    values = asdict(preferences)
    insertion = insert(Account).values(user_id=user_id, **values)
    await session.execute(
        insertion.on_conflict_do_update(
            index_elements=[Account.user_id],
            set_={column: insertion.excluded[column] for column in values},
        )
    )


async def delete_account(session: AsyncSession, user_id: str) -> None:
    """The account's billing rows: its subscriptions' copy and the account.
    As the owner role from 8.4d's script, and as the app role from Account
    (migration 0015)."""
    await session.execute(delete(Subscription).where(Subscription.user_id == user_id))
    await session.execute(delete(Account).where(Account.user_id == user_id))


async def write_tombstone(session: AsyncSession, user_id: str, deleted_at: datetime) -> None:
    insertion = insert(DeletedAccount).values(user_id=user_id, deleted_at=deleted_at)
    await session.execute(
        insertion.on_conflict_do_update(
            index_elements=[DeletedAccount.user_id],
            set_={"deleted_at": insertion.excluded.deleted_at},
        )
    )


async def purge_tombstones(session: AsyncSession, deleted_before: datetime) -> int:
    """Forgets the accounts deleted before `deleted_before`; how many."""
    result = await session.execute(
        delete(DeletedAccount)
        .where(DeletedAccount.deleted_at < deleted_before)
        .returning(DeletedAccount.user_id)
    )
    return len(result.all())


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
    only (8.4b): from then on the account changes it in Account (8.7)."""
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
