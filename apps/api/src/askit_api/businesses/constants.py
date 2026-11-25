from datetime import timedelta
from typing import Final

# Clerk user ids are about 32 characters; Clerk documents no maximum.
OWNER_USER_ID_MAX_LENGTH: Final = 255

# A demo business's name in the demo's URL (/demo/la-terraza): lowercase
# words joined by dashes.
DEMO_SLUG_MAX_LENGTH: Final = 40
DEMO_SLUG_PATTERN: Final = r"^[a-z0-9]+(-[a-z0-9]+)*$"

# The key a widget's snippet names its business by (plan, 8.3): "pk_" and 20
# hexadecimal characters, given by Postgres and never changed (migration 0011).
PUBLIC_KEY_LENGTH: Final = 23
PUBLIC_KEY_PATTERN: Final = r"^pk_[0-9a-f]{20}$"

# A link's address, as in askit.site/c/la-esquina (plan, Phase 8): the same
# words as a demo's, 3 to 40 characters.
# A deleted business's link address stays retired 12 months, so nobody else
# answers at an address its customers knew (plan, 8.4d).
RETIRED_SLUG_FOR: Final = timedelta(days=365)

PUBLIC_SLUG_MIN_LENGTH: Final = 3
PUBLIC_SLUG_MAX_LENGTH: Final = 40
PUBLIC_SLUG_PATTERN: Final = DEMO_SLUG_PATTERN
# Addresses that would pass for Askit itself or one of its pages. Only the
# owner role gives one, to Askit's own business (scripts/set_public_link.py).
RESERVED_PUBLIC_SLUGS: Final = frozenset(
    {
        "account",
        "admin",
        "api",
        "app",
        "askit",
        "ayuda",
        "billing",
        "dashboard",
        "demo",
        "embed",
        "help",
        "legal",
        "login",
        "privacy",
        "signup",
        "soporte",
        "status",
        "support",
        "terms",
        "widget",
        "www",
    }
)
