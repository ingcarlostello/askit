from datetime import timedelta
from typing import Final

# Polar's deliveries weigh a few KB; nothing bigger is one (plan, 8.4a).
MAX_WEBHOOK_BYTES: Final = 1024 * 1024

# How far a delivery's timestamp may be from now, as Standard Webhooks
# recommends: a delivery captured and replayed later is refused.
SIGNATURE_TOLERANCE: Final = timedelta(minutes=5)

# The columns that keep a webhook-id and a Clerk user id (migration 0012).
WEBHOOK_ID_MAX_LENGTH: Final = 255
USER_ID_MAX_LENGTH: Final = 255

# Polar's subscription events, each of which carries the whole subscription
# (API 2026-10). Any other event is only recorded.
SUBSCRIPTION_EVENT_TYPES: Final = frozenset(
    {
        "subscription.created",
        "subscription.updated",
        "subscription.active",
        "subscription.canceled",
        "subscription.uncanceled",
        "subscription.cycled",
        "subscription.revoked",
        "subscription.past_due",
        "subscription.paused",
        "subscription.resumed",
    }
)
