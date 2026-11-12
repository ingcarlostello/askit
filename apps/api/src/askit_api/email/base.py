from dataclasses import dataclass
from typing import Protocol


class EmailError(Exception):
    """The provider refused the email or failed after its own retries. The
    message names a status or a reason, never the address or the content
    (rules, 16)."""


@dataclass(frozen=True)
class EmailMessage:
    to: str
    subject: str
    text: str
    html: str
    # The same key sent again never sends the email twice: a retry, or a run
    # that stopped after the provider took the email but before it was marked.
    idempotency_key: str


class EmailSender(Protocol):
    """Sends email (rules, 2 and 8). The rest of the code depends on this
    protocol, never on a provider's API."""

    async def send(self, message: EmailMessage) -> None:
        """Raises EmailError."""
        ...
