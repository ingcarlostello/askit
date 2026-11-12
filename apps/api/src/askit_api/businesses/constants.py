from typing import Final

# Clerk user ids are about 32 characters; Clerk documents no maximum.
OWNER_USER_ID_MAX_LENGTH: Final = 255

# A demo business's name in the demo's URL (/demo/la-terraza): lowercase
# words joined by dashes.
DEMO_SLUG_MAX_LENGTH: Final = 40
DEMO_SLUG_PATTERN: Final = r"^[a-z0-9]+(-[a-z0-9]+)*$"
