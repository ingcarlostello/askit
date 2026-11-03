from datetime import UTC, datetime, timedelta

from askit_api.core.rate_limit import SlidingWindowRateLimiter

START = datetime(2026, 11, 3, 12, 0, tzinfo=UTC)
WINDOW = timedelta(minutes=10)


def test_blocks_the_hit_after_the_limit_and_says_when_to_retry() -> None:
    limiter = SlidingWindowRateLimiter(max_hits=2, window=WINDOW)

    assert limiter.hit("1.2.3.4", START).is_allowed
    assert limiter.hit("1.2.3.4", START + timedelta(minutes=1)).is_allowed
    blocked = limiter.hit("1.2.3.4", START + timedelta(minutes=2))

    assert not blocked.is_allowed
    assert blocked.retry_after == timedelta(minutes=8)


def test_allows_again_once_the_oldest_hit_leaves_the_window() -> None:
    limiter = SlidingWindowRateLimiter(max_hits=1, window=WINDOW)
    limiter.hit("1.2.3.4", START)

    assert not limiter.hit("1.2.3.4", START + WINDOW - timedelta(seconds=1)).is_allowed
    assert limiter.hit("1.2.3.4", START + WINDOW).is_allowed


def test_counts_each_key_separately() -> None:
    limiter = SlidingWindowRateLimiter(max_hits=1, window=WINDOW)
    limiter.hit("1.2.3.4", START)

    assert limiter.hit("5.6.7.8", START).is_allowed


def test_blocked_hits_do_not_extend_the_wait() -> None:
    limiter = SlidingWindowRateLimiter(max_hits=1, window=WINDOW)
    limiter.hit("1.2.3.4", START)
    limiter.hit("1.2.3.4", START + timedelta(minutes=5))

    assert limiter.hit("1.2.3.4", START + WINDOW).is_allowed
