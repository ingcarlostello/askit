from typing import Final

# Versioned prompt (rules, 17), in askit_api/prompts.
SUGGESTIONS_PROMPT: Final = "suggested_questions.v1"

# Design 2b shows up to four.
MAX_SUGGESTIONS: Final = 4
# A longer one doesn't fit a pill (design 2b); the prompt asks for 60.
SUGGESTION_MAX_CHARS: Final = 80

# What the model reads: the first passage of each document, then the second of
# each, and so on, up to this many characters. Ten megabytes of documents don't
# fit in one call.
SAMPLE_PASSAGES: Final = 12
SAMPLE_MAX_CHARS: Final = 8000

# Four short questions in two languages; more is a runaway reply.
SUGGESTIONS_MAX_TOKENS: Final = 512
# A reply that isn't the expected JSON gets one more try (rules, 17).
MAX_SUGGESTION_ATTEMPTS: Final = 2

MODEL_MAX_LENGTH: Final = 50
PROMPT_VERSION_MAX_LENGTH: Final = 50
# An md5 in hex (repository.passages_fingerprint).
FINGERPRINT_LENGTH: Final = 32
