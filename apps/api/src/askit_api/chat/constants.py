from typing import Final

from askit_api.core.i18n import Locale

QUESTION_MAX_CHARS: Final = 1000

# Versioned prompts (rules, 17), in askit_api/prompts.
ANSWER_PROMPT: Final = "answer.v3"
ANSWER_WITHOUT_DOCUMENTS_PROMPT: Final = "answer_without_documents.v1"

# Room for a few sentences and their citations; more is a runaway answer.
ANSWER_MAX_TOKENS: Final = 1024
WITHOUT_DOCUMENTS_MAX_TOKENS: Final = 512
# A reply that isn't the expected JSON gets one more try (rules, 17).
MAX_ANSWER_ATTEMPTS: Final = 2

# What tells the language of a question when the model doesn't answer it, so
# the refusal still comes in that language (plan, section 6). Only for that:
# words with the same spelling in both languages ("a", "me", "no") say nothing.
SPANISH_MARKS: Final = ("¿", "¡", "ñ")
ACCENTED_VOWELS: Final = frozenset("áéíóúü")
SPANISH_WORDS: Final = frozenset(
    [
        "el",
        "la",
        "los",
        "las",
        "un",
        "una",
        "de",
        "del",
        "en",
        "que",
        "qué",
        "y",
        "es",
        "son",
        "por",
        "para",
        "con",
        "sin",
        "sobre",
        "hay",
        "tienen",
        "tiene",
        "puedo",
        "puede",
        "se",
        "como",
        "cómo",
        "cual",
        "cuál",
        "cuanto",
        "cuánto",
        "cuando",
        "cuándo",
        "donde",
        "dónde",
        "quien",
        "quién",
        "abren",
        "hola",
        "gracias",
        "quiero",
        "mi",
        "su",
        "sus",
        "escribe",
    ]
)
ENGLISH_WORDS: Final = frozenset(
    [
        "the",
        "an",
        "of",
        "to",
        "in",
        "on",
        "and",
        "or",
        "is",
        "are",
        "was",
        "do",
        "does",
        "did",
        "you",
        "your",
        "we",
        "i",
        "my",
        "what",
        "when",
        "where",
        "who",
        "why",
        "how",
        "can",
        "could",
        "have",
        "has",
        "will",
        "would",
        "for",
        "with",
        "it",
        "hello",
        "hi",
        "thanks",
        "please",
    ]
)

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
# For a question that has nothing to do with the business (design 2b).
OFF_TOPIC_REFUSALS: Final[dict[Locale, tuple[str, ...]]] = {
    "en": ("I can only answer with this business's information, and that isn't in it.",),
    "es": ("Solo puedo responder con la información de este negocio, y eso no aparece en ella.",),
}
