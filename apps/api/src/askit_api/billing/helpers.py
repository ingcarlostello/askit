import re
from typing import TypeGuard

from askit_api.billing.constants import USER_ID_MAX_LENGTH
from askit_api.core.config import CLERK_USER_ID_PATTERN


def is_clerk_user_id(value: str | None) -> TypeGuard[str]:
    """Whether a Polar customer's external id is a Clerk user id, as Askit's
    checkout sets it. Any other customer isn't one of Askit's accounts."""
    return (
        value is not None
        and len(value) <= USER_ID_MAX_LENGTH
        and re.fullmatch(CLERK_USER_ID_PATTERN, value) is not None
    )
