from typing import Final, Literal

# Where a conversation happened: Test my bot, the public demo, or the business's
# public link (8.2) or widget (8.3).
type ConversationChannel = Literal["test", "demo", "link", "widget"]
TEST_CHANNEL: Final = "test"
DEMO_CHANNEL: Final = "demo"
LINK_CHANNEL: Final = "link"
WIDGET_CHANNEL: Final = "widget"

# The list comes in pages, the most recent conversations first.
CONVERSATIONS_PAGE_SIZE: Final = 50
# Where a page ends, as the URL carries it: its last conversation's last-message
# time in microseconds since 1970 (17 digits reach the year 5138) and its id.
# [0-9], not \d: the API's validation reads \d as any Unicode digit.
CURSOR_PATTERN: Final = (
    r"^[0-9]{1,17}_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
)

MODEL_MAX_LENGTH: Final = 50
PROMPT_VERSION_MAX_LENGTH: Final = 50
REFUSAL_REASON_MAX_LENGTH: Final = 30

# The stored reasons (chat.helpers.RefusalReason) of a question that has
# nothing to do with the business: the model said so, or nothing in the
# documents came close (plan, 6b). Any other refusal is "not documented".
OFF_TOPIC_REASONS: Final = ("OFF_TOPIC", "BELOW_THRESHOLD")
