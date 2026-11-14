"""Pure rules of the answer (rules, 9): what the model sees, and what Askit
accepts from it."""

import re
import zlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from itertools import takewhile
from typing import Final, Literal

from askit_api.chat.constants import (
    ACCENTED_VOWELS,
    CONTACT_SENTENCES,
    ENGLISH_WORDS,
    OFF_TOPIC_REFUSALS,
    REFUSALS,
    SPANISH_MARKS,
    SPANISH_WORDS,
    UNNAMED_BUSINESS,
    ContactKind,
)
from askit_api.chat.schemas import ModelAnswer
from askit_api.conversations.constants import OFF_TOPIC_REASONS
from askit_api.core.i18n import Locale
from askit_api.retrieval.repository import RetrievedChunk

# Why an answer became the fixed refusal; logged, never shown.
type RefusalReason = Literal[
    "NO_PASSAGES",
    "BELOW_THRESHOLD",
    "INVALID_OUTPUT",
    "NOT_ANSWERABLE",
    "OFF_TOPIC",
    "NO_CITATION",
    "INVENTED_CITATION",
]

WORD: Final = re.compile(r"[^\W\d_]+")


@dataclass(frozen=True)
class CheckedAnswer:
    answer: str
    # The quote of each cited passage, by its index in the retrieved list;
    # None when the model's quote isn't in the passage.
    quotes: dict[int, str | None]


@dataclass(frozen=True)
class ContactChannel:
    kind: ContactKind
    # As the owner wrote it: a number, an email address or a web address.
    value: str


@dataclass(frozen=True)
class ReplyVoice:
    """What the fixed replies say about the business (design 2d): its name, and
    the channel a refusal for what isn't documented points to. Without them,
    the replies say "this business" and point nowhere."""

    business_name: str | None = None
    contact: ContactChannel | None = None


def describe_location(location: Mapping[str, object]) -> str:
    """Where a passage is, for the model: "page 2", "sheet Platos, row 14"…"""
    match location.get("kind"):
        case "page":
            return f"page {location.get('page')}"
        case "slide":
            return f"slide {location.get('slide')}"
        case "row" if location.get("sheet"):
            return f"sheet {location.get('sheet')}, row {location.get('row')}"
        case "row":
            return f"row {location.get('row')}"
        case "section":
            return f"section {location.get('section')}"
        case _:
            return "whole document"


def question_block(question: str) -> str:
    return f"<question>\n{question}\n</question>"


def build_user_message(passages: Sequence[RetrievedChunk], question: str) -> str:
    """The numbered passages, then the question, each marked as data."""
    blocks = [
        f'<passage number="{number}" source="{passage.source_name}, '
        f'{describe_location(passage.location)}">\n{passage.content}\n</passage>'
        for number, passage in enumerate(passages, start=1)
    ]
    return "\n\n".join([*blocks, question_block(question)])


def find_quote(content: str, quote: str) -> str | None:
    """The quote as it appears in the passage, even if the model changed its
    spacing or line breaks; None if it isn't there."""
    words = quote.split()
    if not words:
        return None
    match = re.search(r"\s+".join(re.escape(word) for word in words), content)
    return match.group(0) if match else None


def check_answer(answer: ModelAnswer, passages: Sequence[str]) -> CheckedAnswer | RefusalReason:
    """Accepts an answer only if it cites the passages it was given (rules,
    17). A citation of anything else, or none, turns it into the refusal."""
    if not answer.answerable:
        return "OFF_TOPIC" if answer.off_topic else "NOT_ANSWERABLE"
    if not answer.answer.strip():
        return "NOT_ANSWERABLE"
    if not answer.citations:
        return "NO_CITATION"
    quotes: dict[int, str | None] = {}
    for citation in answer.citations:
        index = citation.passage - 1
        if not 0 <= index < len(passages):
            return "INVENTED_CITATION"
        quotes[index] = quotes.get(index) or find_quote(passages[index], citation.quote)
    return CheckedAnswer(answer=answer.answer.strip(), quotes=quotes)


def passages_reaching(passages: Sequence[RetrievedChunk], threshold: float) -> list[RetrievedChunk]:
    """The passages close enough to the question to count as found. They come
    closest first, so these are the first ones of the list: a passage has the
    same place in what the model sees and in what the owner sees."""
    return list(takewhile(lambda passage: passage.score >= threshold, passages))


def reason_without_answer(found: int, reaching: int) -> RefusalReason:
    """Why there's no answer of the model to check, by how many passages the
    search found and how many reached the threshold."""
    if reaching:
        return "INVALID_OUTPUT"
    return "BELOW_THRESHOLD" if found else "NO_PASSAGES"


def detect_language(question: str, fallback: Locale) -> Locale:
    """The language of a question the model didn't answer; `fallback` when
    nothing in it says."""
    text = question.lower()
    if any(mark in text for mark in SPANISH_MARKS):
        return "es"
    words = WORD.findall(text)
    spanish = sum(word in SPANISH_WORDS or not ACCENTED_VOWELS.isdisjoint(word) for word in words)
    english = sum(word in ENGLISH_WORDS for word in words)
    if spanish == english:
        return fallback
    return "es" if spanish > english else "en"


def refusal_text(locale: Locale, question: str, reason: RefusalReason, *, voice: ReplyVoice) -> str:
    """One of the variants for this kind of refusal, so it doesn't always sound
    the same; the same question always gets the same one. It takes the
    business's voice (voiced_refusal)."""
    is_off_topic = reason in OFF_TOPIC_REASONS
    variants = (OFF_TOPIC_REFUSALS if is_off_topic else REFUSALS)[locale]
    refusal = variants[zlib.crc32(question.encode()) % len(variants)]
    return voiced_refusal(refusal, locale, is_off_topic=is_off_topic, voice=voice)


def voiced_refusal(refusal: str, locale: Locale, *, is_off_topic: bool, voice: ReplyVoice) -> str:
    """A refusal with the business's voice (plan, section 6): an off-topic one
    names the business, and one for what isn't documented ends with the
    business's contact channel, when it has one."""
    business = voice.business_name or UNNAMED_BUSINESS[locale]
    if is_off_topic:
        return refusal.format(business=business)
    if voice.contact is None:
        return refusal
    sentence = CONTACT_SENTENCES[locale][voice.contact.kind]
    return f"{refusal} {sentence.format(business=business, channel=voice.contact.value)}"
