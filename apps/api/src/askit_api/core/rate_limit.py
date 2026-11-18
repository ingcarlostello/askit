import asyncio
from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Final, Protocol

# Past this many keys, keys with no recent hits are dropped so memory stays small.
MAX_TRACKED_KEYS: Final = 10_000
# How often the API drops the keys whose window has passed, even with no new hits.
IDLE_KEYS_SWEEP_INTERVAL: Final = timedelta(minutes=1)


@dataclass(frozen=True)
class RateLimitDecision:
    is_allowed: bool
    retry_after: timedelta


class SlidingWindowRateLimiter:
    """Allows at most `max_hits` per key within a sliding `window`.

    Hits live only in this process's memory: nothing is stored or logged, the
    counts reset when the API restarts and are not shared between replicas.
    That is enough while the API runs as a single process. A key, usually an
    IP, is kept only while it can still be limited: the policies say the API
    holds an IP in memory for a short time.
    """

    def __init__(self, max_hits: int, window: timedelta) -> None:
        self._max_hits = max_hits
        self._window = window
        self._hits: dict[str, deque[datetime]] = {}

    def __len__(self) -> int:
        """How many keys are in memory."""
        return len(self._hits)

    def hit(self, key: str, now: datetime) -> RateLimitDecision:
        if len(self._hits) > MAX_TRACKED_KEYS:
            self.forget_idle_keys(now)

        hits = self._hits.setdefault(key, deque())
        while hits and now - hits[0] >= self._window:
            hits.popleft()

        if len(hits) >= self._max_hits:
            return RateLimitDecision(is_allowed=False, retry_after=self._window - (now - hits[0]))

        hits.append(now)
        return RateLimitDecision(is_allowed=True, retry_after=timedelta(0))

    def forget_idle_keys(self, now: datetime) -> None:
        """Drops every key whose last hit has left the window."""
        idle = [
            key for key, hits in self._hits.items() if not hits or now - hits[-1] >= self._window
        ]
        for key in idle:
            del self._hits[key]


class ForgetsIdleKeys(Protocol):
    """A limiter that holds keys in memory: the rate limiters and the spam guard."""

    def forget_idle_keys(self, now: datetime) -> None: ...


async def forget_idle_keys_every(interval: timedelta, limiters: Sequence[ForgetsIdleKeys]) -> None:
    """Runs for the life of the app: without it, an IP would stay until it
    came back or the API restarted."""
    while True:
        await asyncio.sleep(interval.total_seconds())
        now = datetime.now(UTC)
        for limiter in limiters:
            limiter.forget_idle_keys(now)
