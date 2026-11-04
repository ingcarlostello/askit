"""Splits extracted blocks into chunks (plan, 5.4). Pure functions: no I/O."""

import re
from dataclasses import dataclass
from typing import Final

from askit_api.ingestion.constants import CHUNK_MAX_CHARS, CHUNK_OVERLAP_CHARS
from askit_api.ingestion.extractors.base import BlockLocation, ExtractedBlock

PARAGRAPH_BREAK: Final = re.compile(r"\n\s*\n")
SEPARATOR: Final = "\n\n"


@dataclass(frozen=True)
class TextChunk:
    position: int
    content: str
    location: BlockLocation


def chunk_blocks(
    blocks: list[ExtractedBlock],
    max_chars: int = CHUNK_MAX_CHARS,
    overlap_chars: int = CHUNK_OVERLAP_CHARS,
) -> list[TextChunk]:
    """A chunk never mixes two blocks, so each keeps one citation location
    (a page, a slide, a row, a section). Long blocks are split by paragraphs."""
    pieces = [
        (content, block.location)
        for block in blocks
        for content in split_text(block.text, max_chars, overlap_chars)
    ]
    return [
        TextChunk(position=position, content=content, location=location)
        for position, (content, location) in enumerate(pieces)
    ]


def split_text(text: str, max_chars: int, overlap_chars: int) -> list[str]:
    """Packs whole paragraphs into chunks of at most `max_chars`. Each chunk
    after the first starts with the end of the previous one, so a fact cut in
    two still has its context. A paragraph too long on its own is cut at spaces."""
    if len(text) <= max_chars:
        return [text]
    # Room for the overlap and the paragraph break that joins it.
    unit_limit = max_chars - overlap_chars - len(SEPARATOR)
    units = [
        part
        for paragraph in PARAGRAPH_BREAK.split(text)
        if paragraph.strip()
        for part in _cut(paragraph.strip(), unit_limit)
    ]
    chunks: list[str] = []
    current = ""
    for unit in units:
        candidate = f"{current}{SEPARATOR}{unit}" if current else unit
        if len(candidate) <= max_chars:
            current = candidate
            continue
        chunks.append(current)
        tail = _tail(current, overlap_chars)
        current = f"{tail}{SEPARATOR}{unit}" if tail else unit
    if current:
        chunks.append(current)
    return chunks


def _cut(paragraph: str, limit: int) -> list[str]:
    """Cuts a paragraph longer than `limit` at the last space before it."""
    parts: list[str] = []
    rest = paragraph
    while len(rest) > limit:
        cut = rest.rfind(" ", 0, limit)
        cut = cut if cut > 0 else limit
        parts.append(rest[:cut].strip())
        rest = rest[cut:].strip()
    if rest:
        parts.append(rest)
    return parts


def _tail(text: str, overlap_chars: int) -> str:
    """The last `overlap_chars` of a chunk, starting at a word."""
    if overlap_chars <= 0 or len(text) <= overlap_chars:
        return ""
    start = text.find(" ", len(text) - overlap_chars)
    return text[start:].strip() if start != -1 else ""
