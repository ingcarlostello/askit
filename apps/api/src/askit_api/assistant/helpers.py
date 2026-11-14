"""Pure rules for what the owner writes in the Assistant (rules, 9)."""

import re
import unicodedata
from collections.abc import Sequence
from typing import Final

from pydantic import EmailStr, HttpUrl, TypeAdapter, ValidationError

from askit_api.assistant.constants import (
    HIDDEN_CATEGORIES,
    PHONE_MAX_DIGITS,
    PHONE_MIN_DIGITS,
    ZERO_WIDTH_JOINER,
)
from askit_api.chat.constants import ContactKind

PHONE: Final = re.compile(r"\+[0-9 ().-]+")
EMAIL: TypeAdapter[str] = TypeAdapter(EmailStr)
WEB_ADDRESS: TypeAdapter[HttpUrl] = TypeAdapter(HttpUrl)


def owner_text(value: str, *, max_chars: int, allows_line_breaks: bool = False) -> str | None:
    """A text as it's stored: trimmed, composed (NFC), and None when blank.
    Raises ValueError if it's longer than `max_chars` or has a hidden
    character."""
    if allows_line_breaks:
        value = value.replace("\r\n", "\n").replace("\r", "\n")
    text = unicodedata.normalize("NFC", value).strip()
    if not text:
        return None
    if len(text) > max_chars:
        raise ValueError(f"longer than {max_chars} characters")
    if has_hidden_characters(text, allows_line_breaks=allows_line_breaks):
        raise ValueError("hidden characters")
    return text


def has_hidden_characters(text: str, *, allows_line_breaks: bool) -> bool:
    """Whether it has a character that can hide text or change how it reads
    (HIDDEN_CATEGORIES), other than a line break where one is allowed and the
    joiner of emoji."""
    allowed = {ZERO_WIDTH_JOINER, "\n"} if allows_line_breaks else {ZERO_WIDTH_JOINER}
    return any(
        char not in allowed and unicodedata.category(char) in HIDDEN_CATEGORIES for char in text
    )


def is_contact_value(kind: ContactKind, value: str) -> bool:
    """Whether the value is what its kind asks for: a number with its country
    code, an email address, or a full web address."""
    match kind:
        case "whatsapp" | "phone":
            return is_phone_number(value)
        case "email":
            return _is_valid(EMAIL, value)
        case "url":
            return value.lower().startswith(("http://", "https://")) and _is_valid(
                WEB_ADDRESS, value
            )


def has_repeated_questions(questions: Sequence[tuple[str | None, str | None]]) -> bool:
    """Whether two of the owner's (English, Spanish) questions read the same in
    a language, ignoring case, once a missing language takes the other's text,
    as a visitor would see them."""
    for language in (0, 1):
        seen: set[str] = set()
        for question in questions:
            text = (question[language] or question[1 - language] or "").casefold()
            if text in seen:
                return True
            seen.add(text)
    return False


def is_phone_number(value: str) -> bool:
    digits = sum(char in "0123456789" for char in value)
    return PHONE.fullmatch(value) is not None and PHONE_MIN_DIGITS <= digits <= PHONE_MAX_DIGITS


def _is_valid[T](adapter: TypeAdapter[T], value: str) -> bool:
    try:
        adapter.validate_python(value)
    except ValidationError:
        return False
    return True
