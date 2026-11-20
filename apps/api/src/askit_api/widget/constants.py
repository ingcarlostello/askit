from datetime import timedelta
from typing import Final, Literal

# What an owner may type for one allowed site: a domain or a whole address.
ALLOWED_ORIGIN_INPUT_MAX_CHARS: Final = 300
# A DNS name's longest form.
HOST_MAX_LENGTH: Final = 253
# The hosts a widget may also show on in development, with WIDGET_LOCAL_ORIGINS.
LOCAL_HOSTS: Final = frozenset({"localhost", "127.0.0.1"})

# The logo (plan, 8.3c): PNG, JPEG or WebP up to 256 KB, by its extension and
# its real content (rules, 16).
type LogoFormat = Literal["png", "jpeg", "webp"]
LOGO_MAX_BYTES: Final = 256 * 1024
LOGO_FORMAT_BY_EXTENSION: Final[dict[str, LogoFormat]] = {
    ".png": "png",
    ".jpg": "jpeg",
    ".jpeg": "jpeg",
    ".webp": "webp",
}
LOGO_CONTENT_TYPES: Final[dict[LogoFormat, str]] = {
    "png": "image/png",
    "jpeg": "image/jpeg",
    "webp": "image/webp",
}
# A logo's version is the SHA-256 of its image, in hexadecimal.
LOGO_VERSION_LENGTH: Final = 64
# Logos are asked through askit.site's server, which caches them: this only
# stops a flood from one IP.
LOGO_REQUESTS_PER_IP: Final = 120
LOGO_IP_WINDOW: Final = timedelta(minutes=1)
# At its current version a logo never changes, since a new one gets a new
# version; at any other, the current logo is checked again on every use.
LOGO_CACHE_AT_VERSION: Final = "public, max-age=31536000, immutable"
LOGO_CACHE_OTHERWISE: Final = "no-cache"
