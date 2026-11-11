"""Where a text without real headings splits into passages (plan, Phase 6). Only
a guess from how each line reads, so it stays on the safe side: a line that
isn't clearly a title leaves the text as it was. Pure functions: no I/O."""

import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Final

PARAGRAPH_BREAK: Final = re.compile(r"\n\s*\n")
TITLE_MAX_CHARS: Final = 60
QUESTION_MAX_CHARS: Final = 120
# Written as an escape: an en dash looks just like a hyphen here.
BULLETS: Final = ("-", "\u2013", "—", "•", "*", "·")
# A line ending like this is a sentence or a list item, not a title.
NOT_A_TITLE_END: Final = (".", ",", ";", ":", "!", "?")
TEXT_END: Final = (".", "!", ";")
SENTENCE_END: Final = (".", "!", "?")


@dataclass(frozen=True)
class Section:
    title: str | None
    text: str


def join_wrapped_lines(text: str) -> str:
    """A PDF gives its visual lines as if they were breaks. A line starting in
    lowercase after one that didn't end a sentence is the same sentence."""
    joined: list[str] = []
    for line in text.split("\n"):
        previous = joined[-1] if joined else ""
        if previous and line[:1].islower() and not previous.endswith(SENTENCE_END):
            joined[-1] = f"{previous} {line}"
        else:
            joined.append(line)
    return "\n".join(joined)


def with_next_line(lines: Sequence[str]) -> list[tuple[str, str | None]]:
    """Each line with the next one that has text, None after the last."""
    paired: list[tuple[str, str | None]] = []
    following: str | None = None
    for line in reversed(lines):
        paired.append((line, following))
        if line.strip():
            following = line
    paired.reverse()
    return paired


def is_question_title(line: str, next_line: str) -> bool:
    """A question with its answer below. Several in a row have no answer yet."""
    return (
        line.endswith("?")
        and len(line) <= QUESTION_MAX_CHARS
        and not line.startswith(BULLETS)
        and not next_line.endswith("?")
    )


def split_paragraphs(text: str) -> list[str]:
    return [part.strip() for part in PARAGRAPH_BREAK.split(text) if part.strip()]


def split_sections(text: str) -> list[Section]:
    """One section per title, with its text; what has no title, one per
    paragraph. A lone line above the first title (usually the document's name)
    goes with that section: alone it would be a passage with no information."""
    sections = _split_at_titles(text)
    if len(sections) > 1 and sections[0].title is None and is_label(sections[0].text):
        first, second, *rest = sections
        sections = [Section(second.title, f"{first.text}\n{second.text}"), *rest]
    return [
        piece
        for section in sections
        for piece in (
            [section]
            if section.title
            else [Section(None, part) for part in split_paragraphs(section.text)]
        )
    ]


def _split_at_titles(text: str) -> list[Section]:
    sections: list[Section] = []
    title: str | None = None
    body: list[str] = []
    for line, next_line in with_next_line(text.split("\n")):
        if next_line is not None and is_title(line, next_line):
            _close(sections, title, body)
            title, body = line, [line]
        else:
            body.append(line)
    _close(sections, title, body)
    return sections


def _close(sections: list[Section], title: str | None, body: list[str]) -> None:
    text = "\n".join(body).strip()
    if text:
        sections.append(Section(title, text))


def is_title(line: str, next_line: str) -> bool:
    """A question above its answer, or a short line above text."""
    return is_question_title(line, next_line) or (is_label(line) and _reads_as_text(next_line))


def is_label(line: str) -> bool:
    """A short line that could name what follows: no final punctuation."""
    return (
        0 < len(line) <= TITLE_MAX_CHARS
        and "\n" not in line
        and line[0].isupper()
        and not line.endswith(NOT_A_TITLE_END)
    )


def _reads_as_text(line: str) -> bool:
    """What can sit under a title. A list of short lines (a menu with prices)
    doesn't, so it isn't split line by line."""
    if line.endswith("?"):
        return False
    return (
        line.endswith(TEXT_END)
        or line.startswith(BULLETS)
        or ":" in line
        or len(line) > TITLE_MAX_CHARS
    )
