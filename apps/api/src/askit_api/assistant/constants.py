from typing import Final

# What the owner writes in the Assistant (plan, 5.6; design 2d), in characters.
NAME_MAX_CHARS: Final = 60
GREETING_MAX_CHARS: Final = 300
CONTACT_VALUE_MAX_CHARS: Final = 200
CONTACT_KIND_MAX_LENGTH: Final = 20

# A phone or WhatsApp number in international format: "+", then the country
# code and the number, 8 to 15 digits in all (E.164), with spaces, dots,
# hyphens or parentheses between them if the owner likes.
PHONE_MIN_DIGITS: Final = 8
PHONE_MAX_DIGITS: Final = 15

# Unicode categories that can hide text or change how it reads: control and
# format characters (tabs, bidi overrides, zero-width spaces), surrogates, and
# line and paragraph separators.
HIDDEN_CATEGORIES: Final = frozenset({"Cc", "Cf", "Cs", "Zl", "Zp"})
# The one format character an owner's text keeps: it joins two emoji into one,
# as in the chef (a man and a frying pan).
ZERO_WIDTH_JOINER: Final = "\u200d"
