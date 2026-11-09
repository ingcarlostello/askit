from typing import Final

from askit_api.core.i18n import Locale

QUESTION_MAX_CHARS: Final = 1000

# Versioned prompts (rules, 17), in askit_api/prompts.
ANSWER_PROMPT: Final = "answer.v1"
ANSWER_WITHOUT_DOCUMENTS_PROMPT: Final = "answer_without_documents.v1"

# Room for a few sentences and their citations; more is a runaway answer.
ANSWER_MAX_TOKENS: Final = 1024
WITHOUT_DOCUMENTS_MAX_TOKENS: Final = 512
# A reply that isn't the expected JSON gets one more try (rules, 17).
MAX_ANSWER_ATTEMPTS: Final = 2

# The bot's fixed refusal (plan, section 6), in the language of the question.
# The variant that names the business waits until a business has a name (Phase 8).
REFUSALS: Final[dict[Locale, tuple[str, ...]]] = {
    "en": (
        "That's not in my database.",
        "I don't have information about that in my documents.",
    ),
    "es": (
        "Eso no está en mi base de datos.",
        "No tengo información sobre eso en mis documentos.",
    ),
}
