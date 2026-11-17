"""The spam guard (plan, 10.3): in front of every question a visitor sends,
before the limits and any search or model call (rules, 17).

Everything lives in this process's memory, like the rate limiters: nothing is
stored or logged, and it starts again when the API restarts. That is enough
while the API runs as one process and one replica (plan, Phase 8). Questions
are kept only as keyed fingerprints, never as text."""

import hashlib
import hmac
import secrets
from collections import deque
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Final, Literal

from askit_api.core.rate_limit import MAX_TRACKED_KEYS
from askit_api.limits.constants import (
    SPAM_IP_MESSAGES_PER_MINUTE,
    SPAM_MESSAGES_PER_MINUTE,
    SPAM_REPEAT_WINDOW,
    SPAM_REPEATS,
    SPAM_WINDOW,
)

# The rule a message broke, which the API logs to tune the thresholds.
SpamRule = Literal["messages_per_minute", "repeats", "ip_messages_per_minute", "barred_ip"]

# Earlier than any time the guard sees: a block or a bar that never was.
_NEVER: Final = datetime.min.replace(tzinfo=UTC)


@dataclass(frozen=True)
class SpamMessage:
    """A question, as the spam guard sees it."""

    # The business it goes to: each business is counted on its own.
    scope: str
    # Who sends it: the account in the demo, the visitor token on the link.
    visitor: str
    # Where from, as our web server forwarded it; None if it didn't.
    ip: str | None
    # Only its keyed fingerprint is kept.
    question: str


@dataclass(frozen=True)
class SpamBlock:
    """A message turned away, and when its visitor may write again."""

    until: datetime
    # None when its visitor or its IP was already blocked.
    rule: SpamRule | None


@dataclass
class _Visitor:
    first_seen: datetime
    last_seen: datetime
    # Its messages let through within SPAM_WINDOW.
    recent: deque[datetime] = field(default_factory=deque)
    # The last message, and how many times in a row it came.
    fingerprint: bytes | None = None
    repeats: int = 0
    blocked_until: datetime = _NEVER


@dataclass
class _Ip:
    # Messages let through within SPAM_WINDOW, from every visitor behind it.
    recent: deque[datetime] = field(default_factory=deque)
    blocked_until: datetime = _NEVER
    # A visitor blocked here bars every visitor first seen since then.
    barred_since: datetime = _NEVER
    barred_until: datetime = _NEVER


class SpamGuard:
    """More than SPAM_MESSAGES_PER_MINUTE messages a minute, or the same one
    SPAM_REPEATS times in a row, block the visitor for `block`. That also bars
    new visitors from that IP on that business: the same person, with a new
    account or new cookies. An IP alone is only blocked above
    SPAM_IP_MESSAGES_PER_MINUTE, since many people can share one.

    A message turned away counts toward no rule, so a blocked visitor who keeps
    writing never blocks the others behind their IP.
    """

    def __init__(self, block: timedelta) -> None:
        self._block = block
        # Per process: a fingerprint means nothing outside this memory.
        self._key = secrets.token_bytes(32)
        self._visitors: dict[tuple[str, str], _Visitor] = {}
        self._ips: dict[tuple[str, str], _Ip] = {}

    def __len__(self) -> int:
        """How many visitors and IPs are in memory."""
        return len(self._visitors) + len(self._ips)

    def check(self, message: SpamMessage, now: datetime) -> SpamBlock | None:
        """None lets the message through, and counts it; a block turns it away."""
        if len(self) > MAX_TRACKED_KEYS:
            self.forget_idle_keys(now)
        visitor = self._visitors.setdefault(
            (message.scope, message.visitor), _Visitor(first_seen=now, last_seen=now)
        )
        ip = self._ip(message)

        blocked_until = max(visitor.blocked_until, ip.blocked_until if ip else _NEVER)
        if blocked_until > now:
            return SpamBlock(blocked_until, rule=None)
        if ip is not None and ip.barred_until > now and visitor.first_seen >= ip.barred_since:
            visitor.blocked_until = ip.barred_until
            return SpamBlock(ip.barred_until, rule="barred_ip")

        fingerprint = self._fingerprint(message.question)
        _forget_older(visitor.recent, now)
        is_repeat = (
            fingerprint == visitor.fingerprint and now - visitor.last_seen < SPAM_REPEAT_WINDOW
        )
        repeats = visitor.repeats + 1 if is_repeat else 1
        if repeats >= SPAM_REPEATS:
            return self._block_visitor(visitor, ip, rule="repeats", now=now)
        if len(visitor.recent) >= SPAM_MESSAGES_PER_MINUTE:
            return self._block_visitor(visitor, ip, rule="messages_per_minute", now=now)
        if ip is not None:
            _forget_older(ip.recent, now)
            if len(ip.recent) >= SPAM_IP_MESSAGES_PER_MINUTE:
                ip.blocked_until = now + self._block
                return SpamBlock(ip.blocked_until, rule="ip_messages_per_minute")
            ip.recent.append(now)

        visitor.recent.append(now)
        visitor.fingerprint = fingerprint
        visitor.repeats = repeats
        visitor.last_seen = now
        return None

    def give_back(self, message: SpamMessage, at: datetime) -> None:
        """Uncounts a message let through `at`: a failure on Askit's side gives
        the question back (plan, 10.3), so asking it again isn't a repeat."""
        visitor = self._visitors.get((message.scope, message.visitor))
        if visitor is not None:
            _remove(visitor.recent, at)
            if visitor.fingerprint == self._fingerprint(message.question):
                visitor.repeats = max(visitor.repeats - 1, 0)
        ip = self._ips.get((message.scope, message.ip)) if message.ip else None
        if ip is not None:
            _remove(ip.recent, at)

    def forget_idle_keys(self, now: datetime) -> None:
        """Forgets a visitor once its block is over and it has been quiet for a
        block's length: until then, a bar on its IP doesn't take it for a new
        one. Forgets an IP once its block and its bar are over and a minute has
        passed: the policies say the API holds an IP in memory for a short time."""
        idle_visitors = [
            key
            for key, visitor in self._visitors.items()
            if visitor.blocked_until <= now and now - visitor.last_seen >= self._block
        ]
        for key in idle_visitors:
            del self._visitors[key]
        idle_ips = [
            key
            for key, ip in self._ips.items()
            if max(ip.blocked_until, ip.barred_until) <= now
            and (not ip.recent or now - ip.recent[-1] >= SPAM_WINDOW)
        ]
        for key in idle_ips:
            del self._ips[key]

    def _ip(self, message: SpamMessage) -> _Ip | None:
        if message.ip is None:
            return None
        return self._ips.setdefault((message.scope, message.ip), _Ip())

    def _block_visitor(
        self, visitor: _Visitor, ip: _Ip | None, *, rule: SpamRule, now: datetime
    ) -> SpamBlock:
        until = now + self._block
        visitor.blocked_until = until
        # Once the block is over, the visitor starts afresh.
        visitor.recent.clear()
        visitor.fingerprint = None
        visitor.repeats = 0
        if ip is not None:
            if ip.barred_until <= now:
                ip.barred_since = now
            ip.barred_until = max(ip.barred_until, until)
        return SpamBlock(until, rule)

    def _fingerprint(self, question: str) -> bytes:
        # The same message, whatever its case or spacing.
        normalized = " ".join(question.casefold().split())
        return hmac.digest(self._key, normalized.encode(), hashlib.sha256)


def _forget_older(times: deque[datetime], now: datetime) -> None:
    """Drops the times that have left SPAM_WINDOW."""
    while times and now - times[0] >= SPAM_WINDOW:
        times.popleft()


def _remove(times: deque[datetime], at: datetime) -> None:
    if at in times:
        times.remove(at)
