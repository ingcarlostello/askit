from typing import Final

# Clerk user ids are about 32 characters; Clerk documents no maximum.
OWNER_USER_ID_MAX_LENGTH: Final = 255

# A demo business's name in the demo's URL (/demo/la-terraza): lowercase
# words joined by dashes.
DEMO_SLUG_MAX_LENGTH: Final = 40
DEMO_SLUG_PATTERN: Final = r"^[a-z0-9]+(-[a-z0-9]+)*$"

# A link's address, as in askit.site/c/la-esquina (plan, Phase 8): the same
# words as a demo's, 3 to 40 characters.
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
