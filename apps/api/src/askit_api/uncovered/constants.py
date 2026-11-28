from datetime import timedelta
from typing import Final, Literal

from askit_api.chat.helpers import RefusalReason
from askit_api.conversations.constants import DEMO_CHANNEL, LINK_CHANNEL, WIDGET_CHANNEL

# Where a refusal becomes an uncovered question (plan, 8.5): a business's link
# and widget, and the demo for a demo business. Never Test my bot.
RECORDED_CHANNELS: Final = (LINK_CHANNEL, WIDGET_CHANNEL, DEMO_CHANNEL)
type UncoveredChannel = Literal["link", "widget", "demo"]
# Where a later answer with a source resolves a group or adds it a hit: the
# link and the widget, never the demo (plan, 6.1) or Test my bot.
HIT_CHANNELS: Final = (LINK_CHANNEL, WIDGET_CHANNEL)

# A question joins a group when its cosine similarity to the group's first
# question is at or above this: measured precision first, with voyage-4's
# question vectors (plan, 8.5a1; eval/results/2026-11-27-grouping.md).
GROUPING_CUT: Final = 0.84

type GroupStatus = Literal["open", "resolved", "dismissed"]
# How a group was last resolved: by the FAQ "Answer it" saved, marked as
# covered, or by a later answer with a source.
type ResolvedBy = Literal["faq", "covered", "answer"]
# What the owner can do with a group besides answering it (plan, 8.5b2).
type OwnerAction = Literal["dismiss", "restore", "cover", "reopen", "move"]

# "Answer it" (plan, 8.5b2): the FAQ's name in Documents and in its citations
# starts with this, and its answer is at most this long.
FAQ_TITLE_PREFIX: Final = "FAQ · "
FAQ_ANSWER_MAX_CHARS: Final = 10_000

# The refusal the similarity threshold makes, without the model (rules, 17): a
# group with only these says the assistant didn't read it.
THRESHOLD_REFUSAL: Final[RefusalReason] = "BELOW_THRESHOLD"

# The owner's list (plan, 8.5b1): the period's most asked groups, at most this
# many; the list says when more matched.
LIST_MAX_GROUPS: Final = 100
# A group's detail shows its most recent wordings, at most this many.
WORDINGS_MAX: Final = 50
# How far back a period may start: 90 of the owner's local days, and one more
# for their time zone and the clocks.
PERIOD_MAX: Final = timedelta(days=91)

# How long the recording waits, in its own transaction, before it gives up: for
# the business's lock, and for each statement. The visitor's reply waits for it.
LOCK_TIMEOUT: Final = "1s"
STATEMENT_TIMEOUT: Final = "2s"
# The advisory lock's key, with the business's id after it.
LOCK_KEY_PREFIX: Final = "uncovered:"

KIND_MAX_LENGTH: Final = 20
STATUS_MAX_LENGTH: Final = 20
CHANNEL_MAX_LENGTH: Final = 20
