from typing import Final

# What an owner may type for one allowed site: a domain or a whole address.
ALLOWED_ORIGIN_INPUT_MAX_CHARS: Final = 300
# A DNS name's longest form.
HOST_MAX_LENGTH: Final = 253
# The hosts a widget may also show on in development, with WIDGET_LOCAL_ORIGINS.
LOCAL_HOSTS: Final = frozenset({"localhost", "127.0.0.1"})
