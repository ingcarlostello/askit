from dataclasses import asdict, dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.billing.models import ProcessedWebhookEvent, Subscription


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


@dataclass(frozen=True)
class SubscriptionCopy:
    id: UUID
    user_id: str
    customer_id: UUID
    product_id: UUID
    status: str
    current_period_start: datetime
    current_period_end: datetime
    cancel_at_period_end: bool
    canceled_at: datetime | None
    ends_at: datetime | None
    ended_at: datetime | None
    past_due_at: datetime | None
    modified_at: datetime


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
