from typing import Final, Literal

from askit_api.conversations.constants import DEMO_CHANNEL, LINK_CHANNEL, WIDGET_CHANNEL

# Where a refusal becomes an uncovered question (plan, 8.5): a business's link
# and widget, and the demo for a demo business. Never Test my bot.
RECORDED_CHANNELS: Final = (LINK_CHANNEL, WIDGET_CHANNEL, DEMO_CHANNEL)

# A question joins a group when its cosine similarity to the group's first
# question is at or above this: measured precision first, with voyage-4's
# question vectors (plan, 8.5a1; eval/results/2026-11-27-grouping.md).
GROUPING_CUT: Final = 0.84

type GroupStatus = Literal["open", "resolved", "dismissed"]

# How long the recording waits, in its own transaction, before it gives up: for
# the business's lock, and for each statement. The visitor's reply waits for it.
LOCK_TIMEOUT: Final = "1s"
STATEMENT_TIMEOUT: Final = "2s"
# The advisory lock's key, with the business's id after it.
LOCK_KEY_PREFIX: Final = "uncovered:"

KIND_MAX_LENGTH: Final = 20
STATUS_MAX_LENGTH: Final = 20
CHANNEL_MAX_LENGTH: Final = 20
