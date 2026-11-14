from typing import Final, Literal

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
# For a question that has nothing to do with the business (design 2b). It names
# the business (design 2d).
OFF_TOPIC_REFUSALS: Final[dict[Locale, tuple[str, ...]]] = {
    "en": ("I can only answer with {business}'s information, and that isn't in it.",),
    "es": ("Solo puedo responder con la información de {business}, y eso no aparece en ella.",),
}
# What the replies call a business whose owner hasn't written its name.
UNNAMED_BUSINESS: Final[dict[Locale, str]] = {"en": "this business", "es": "este negocio"}

# How a customer can reach the business (plan, section 6): a kind and its value,
# which reads the same in both languages.
type ContactKind = Literal["whatsapp", "phone", "email", "url"]
# Ends a refusal for what isn't documented when the business has a channel;
# never an off-topic one (plan, section 6; design 2d).
CONTACT_SENTENCES: Final[dict[Locale, dict[ContactKind, str]]] = {
    "en": {
        "whatsapp": "I recommend contacting {business} on WhatsApp at {channel}.",
        "phone": "I recommend calling {business} at {channel}.",
        "email": "I recommend writing to {business} at {channel}.",
        "url": "I recommend contacting {business} at {channel}.",
    },
    "es": {
        "whatsapp": "Te recomiendo contactar a {business} por WhatsApp al {channel}.",
        "phone": "Te recomiendo llamar a {business} al {channel}.",
        "email": "Te recomiendo escribirle a {business} al correo {channel}.",
        "url": "Te recomiendo contactar a {business} en {channel}.",
    },
}
