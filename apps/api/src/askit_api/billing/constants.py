from datetime import timedelta
from typing import Final

# Polar's deliveries weigh a few KB; nothing bigger is one (plan, 8.4a).
MAX_WEBHOOK_BYTES: Final = 1024 * 1024

# How far a delivery's timestamp may be from now, as Standard Webhooks
# recommends: a delivery captured and replayed later is refused.
SIGNATURE_TOLERANCE: Final = timedelta(minutes=5)

# After a failed renewal, the link and the widget answer this much longer,
# with a notice; then only Billing stays open (plan, 10.3).
PAYMENT_GRACE: Final = timedelta(days=7)
# An ended plan's data is kept this long (plan, 10.3); after it, the account
# is like one that never paid.
DATA_KEPT_FOR: Final = timedelta(days=30)
# A checkout started this recently that no subscription came from yet is a
# payment on its way ("Setting up your assistant", 8.4e). Polar's checkouts
# last 24 hours, but its webhook arrives seconds after paying: an abandoned
# checkout shouldn't keep the account waiting for a day.
CHECKOUT_WAIT: Final = timedelta(hours=1)

# The longest return address Polar takes.
URL_MAX_LENGTH: Final = 2083

# The columns that keep a webhook-id and a Clerk user id (migration 0012).
WEBHOOK_ID_MAX_LENGTH: Final = 255
USER_ID_MAX_LENGTH: Final = 255

# The dashboard's look until the account picks another in Account (plan,
# 8.7; migration 0015's defaults): light, with no card shadow (plan, v24).
DEFAULT_THEME: Final = "light"
DEFAULT_CARD_SHADOW: Final = "none"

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
