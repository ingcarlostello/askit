from datetime import timedelta
from typing import Final

NAME_MAX_LENGTH: Final = 80
EMAIL_MAX_LENGTH: Final = 254

# Anti-abuse: sign-up attempts allowed per visitor IP in a sliding window.
SIGNUPS_PER_IP: Final = 5
SIGNUP_WINDOW: Final = timedelta(minutes=10)

# Shared bucket for calls that arrive without a usable IP.
UNKNOWN_CLIENT: Final = "unknown"
