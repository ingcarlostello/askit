from askit_api.conversations.constants import OFF_TOPIC_REASONS
from askit_api.conversations.schemas import RefusalKind


def refusal_kind(reason: str | None) -> RefusalKind | None:
    """Which refusal a stored reason is, as the owner sees it; None for an
    answer."""
    if reason is None:
        return None
    return "off_topic" if reason in OFF_TOPIC_REASONS else "not_documented"
