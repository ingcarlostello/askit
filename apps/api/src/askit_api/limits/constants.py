from datetime import timedelta
from typing import Final

# How long an answer may take once its question is counted. Under the web's
# 60 s wait (ANSWER_TIMEOUT_MS in apps/web), so the API gives up and gives the
# question back first: the person is told it didn't count, and it didn't.
ANSWER_TIME_CAP_SECONDS: Final = 50.0

# Where the owner is first told the period's questions are running out, in
# the dashboard and by email (plan, 8.6); the second notice comes at 100 %.
NEAR_LIMIT_PERCENT: Final = 80

# The spam guard (plan, 10.3), to tune with real use. How long it blocks is
# SPAM_BLOCK_MINUTES, an environment variable (rules, 10).
SPAM_WINDOW: Final = timedelta(minutes=1)
# More messages than this from one visitor within the window are spam…
SPAM_MESSAGES_PER_MINUTE: Final = 8
# …and so is the same message this many times in a row, each one within
# SPAM_REPEAT_WINDOW of the one before.
SPAM_REPEATS: Final = 3
SPAM_REPEAT_WINDOW: Final = timedelta(minutes=10)
# Many people can share an IP (a restaurant's wifi, a mobile network), so an IP
# alone is only blocked above this many messages within the window, from every
# visitor behind it.
SPAM_IP_MESSAGES_PER_MINUTE: Final = 30
