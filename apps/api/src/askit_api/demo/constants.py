from datetime import timedelta
from typing import Final

# The backup per IP (plan, 10.3): many people can share an IP (an office, a
# mobile network), so it's well above what one account may ask in a day.
QUESTIONS_PER_IP: Final = 50
IP_WINDOW: Final = timedelta(hours=1)
# The key for a request whose IP the web server didn't send.
UNKNOWN_CLIENT: Final = "unknown"

# What the visitor sees of each passage found: no relevance or cost (design 2c).
VISITOR_PASSAGE_FIELDS: Final = {
    "chunk_id",
    "source_name",
    "format",
    "location",
    "content",
    "cited",
    "quote",
}
