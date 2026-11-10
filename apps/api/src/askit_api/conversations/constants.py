from typing import Final, Literal

# Where a conversation happened. Test my bot's are the only ones until the
# demo (Phase 7) and the widget and the link (Phase 8).
type ConversationChannel = Literal["test"]
TEST_CHANNEL: Final = "test"

# The list shows the most recent conversations; paging comes with the
# customer channels (Phase 8).
CONVERSATIONS_LIMIT: Final = 50

MODEL_MAX_LENGTH: Final = 50
PROMPT_VERSION_MAX_LENGTH: Final = 50
REFUSAL_REASON_MAX_LENGTH: Final = 30

# The stored reasons (chat.helpers.RefusalReason) of a question that has
# nothing to do with the business: the model said so, or nothing in the
# documents came close (plan, 6b). Any other refusal is "not documented".
OFF_TOPIC_REASONS: Final = ("OFF_TOPIC", "BELOW_THRESHOLD")
