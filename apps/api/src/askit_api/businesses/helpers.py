import re
from typing import Literal

from askit_api.businesses.constants import (
    PUBLIC_SLUG_MAX_LENGTH,
    PUBLIC_SLUG_MIN_LENGTH,
    PUBLIC_SLUG_PATTERN,
    RESERVED_PUBLIC_SLUGS,
)

type PublicSlugProblem = Literal["format", "reserved"]


def public_slug_problem(slug: str, *, allow_reserved: bool) -> PublicSlugProblem | None:
    """What keeps `slug` from being a link's address (plan, Phase 8), or None.
    The database checks the format too; reserved words only the owner role
    may give."""
    is_sized = PUBLIC_SLUG_MIN_LENGTH <= len(slug) <= PUBLIC_SLUG_MAX_LENGTH
    if not is_sized or re.fullmatch(PUBLIC_SLUG_PATTERN, slug) is None:
        return "format"
    if slug in RESERVED_PUBLIC_SLUGS and not allow_reserved:
        return "reserved"
    return None
