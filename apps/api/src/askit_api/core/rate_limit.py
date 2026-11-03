from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Final

# Past this many keys, keys with no recent hits are dropped so memory stays small.
MAX_TRACKED_KEYS: Final = 10_000


@dataclass(frozen=True)
class RateLimitDecision:
    is_allowed: bool
    retry_after: timedelta


class SlidingWindowRateLimiter:
    """Allows at most `max_hits` per key within a sliding `window`.

    Hits live only in this process's memory: nothing is stored or logged, the
    counts reset when the API restarts and are not shared between replicas.
    That is enough while the API runs as a single process.
    """

    def __init__(self, max_hits: int, window: timedelta) -> None:
        self._max_hits = max_hits
        self._window = window
        self._hits: dict[str, deque[datetime]] = {}

    def hit(self, key: str, now: datetime) -> RateLimitDecision:
        if len(self._hits) > MAX_TRACKED_KEYS:
            self._forget_idle_keys(now)

        hits = self._hits.setdefault(key, deque())
        while hits and now - hits[0] >= self._window:
            hits.popleft()

        if len(hits) >= self._max_hits:
            return RateLimitDecision(is_allowed=False, retry_after=self._window - (now - hits[0]))

        hits.append(now)
        return RateLimitDecision(is_allowed=True, retry_after=timedelta(0))

    def _forget_idle_keys(self, now: datetime) -> None:
        idle = [
            key for key, hits in self._hits.items() if not hits or now - hits[-1] >= self._window
        ]
        for key in idle:
            del self._hits[key]
