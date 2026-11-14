from datetime import UTC, datetime


def get_now() -> datetime:
    """The time the daily limits count by; tests replace it to cross a day."""
    return datetime.now(UTC)
