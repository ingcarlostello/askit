from typing import Final

# How long an answer may take once its question is counted. Under the web's
# 60 s wait (ANSWER_TIMEOUT_MS in apps/web), so the API gives up and gives the
# question back first: the person is told it didn't count, and it didn't.
ANSWER_TIME_CAP_SECONDS: Final = 50.0
