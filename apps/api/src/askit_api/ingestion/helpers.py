import re
from collections.abc import Sequence
from typing import TypeIs

from askit_api.ingestion.constants import FORMAT_BY_EXTENSION, DocumentFormat
from askit_api.ingestion.exceptions import ContentMismatchError

# Spaces, tabs and no-break spaces (U+00A0, common in text from Word and PDF).
_BLANK_RUNS = re.compile(r"[ \t" + chr(0xA0) + "]+")
_EXTRA_NEWLINES = re.compile(r"\n{3,}")


def is_document_format(value: str) -> TypeIs[DocumentFormat]:
    """For a format read back from the database, where it is a plain string."""
    return value in FORMAT_BY_EXTENSION.values()


def normalize_text(text: str) -> str:
    """Collapses spaces and blank lines, keeping paragraph breaks."""
    lines = [_BLANK_RUNS.sub(" ", line).strip() for line in text.replace("\r\n", "\n").split("\n")]
    return _EXTRA_NEWLINES.sub("\n\n", "\n".join(lines)).strip()


def decode_text(data: bytes) -> str:
    """UTF-8 (with or without BOM), else Windows-1252, what Excel often saves."""
    if b"\x00" in data:
        raise ContentMismatchError()
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            return data.decode("cp1252")
        except UnicodeDecodeError as error:
            raise ContentMismatchError() from error


def row_to_text(headers: Sequence[str], values: Sequence[object]) -> str:
    """A table row with its column names, so the embedding makes sense on its
    own (plan, 5.4): "Product: X · Price: Y". Empty cells are skipped."""
    parts: list[str] = []
    for index, value in enumerate(values):
        cell = "" if value is None else str(value).strip()
        if not cell:
            continue
        header = headers[index].strip() if index < len(headers) else ""
        parts.append(f"{header}: {cell}" if header else cell)
    return " · ".join(parts)


def table_to_lines(rows: Sequence[Sequence[str]]) -> list[str]:
    """A table as text: its first row names the columns of the others."""
    if not rows:
        return []
    headers, *body = rows
    if not body:
        return [" · ".join(cell.strip() for cell in headers if cell.strip())]
    return [line for line in (row_to_text(headers, row) for row in body) if line]
