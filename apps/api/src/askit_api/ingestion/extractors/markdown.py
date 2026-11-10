import re
from typing import Final

from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.exceptions import NoExtractableTextError
from askit_api.ingestion.extractors.base import DocumentLocation, ExtractedBlock, SectionLocation
from askit_api.ingestion.helpers import decode_text, normalize_text
from askit_api.ingestion.sections import is_question_title, split_paragraphs, with_next_line

HEADING: Final = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
FENCE: Final = re.compile(r"^\s*(```|~~~)")
BOLD_LINE: Final = re.compile(r"^\*\*((?:(?!\*\*).)+)\*\*$")
BOLD: Final = re.compile(r"\*\*(.+?)\*\*")


class MarkdownExtractor:
    """One block per title; the title goes in the citation (plan, 5.4). What
    a pasted FAQ becomes, so a whole line in bold or a question above its
    answer is a title too."""

    format_id: DocumentFormat = "md"

    def extract(self, data: bytes) -> list[ExtractedBlock]:
        blocks: list[ExtractedBlock] = []
        heading: str | None = None
        lines: list[str] = []
        in_code = False
        for line, next_line in with_next_line(decode_text(data).splitlines()):
            if FENCE.match(line):
                in_code = not in_code
            title = None if in_code else _title(line, next_line)
            if title:
                _close_section(blocks, heading, lines)
                heading, lines = title, [title]
            else:
                lines.append(line if in_code else _without_bold(line))
        _close_section(blocks, heading, lines)

        if not blocks:
            raise NoExtractableTextError()
        return blocks


def _title(line: str, next_line: str | None) -> str | None:
    heading = HEADING.match(line)
    if heading:
        return _without_bold(heading.group(1))
    # A line with nothing of its own below it isn't a title: it's the text.
    if next_line is None or HEADING.match(next_line) or BOLD_LINE.match(next_line.strip()):
        return None
    text = line.strip()
    bold = BOLD_LINE.match(text)
    if bold:
        return bold.group(1).strip().rstrip(":").strip() or None
    return text if is_question_title(text, next_line.strip()) else None


def _without_bold(line: str) -> str:
    return BOLD.sub(r"\1", line)


def _close_section(blocks: list[ExtractedBlock], heading: str | None, lines: list[str]) -> None:
    text = normalize_text("\n".join(lines))
    if heading is None:
        blocks.extend(
            ExtractedBlock(text=paragraph, location=DocumentLocation())
            for paragraph in split_paragraphs(text)
        )
    # A heading with nothing under it adds no information.
    elif text != heading:
        blocks.append(ExtractedBlock(text=text, location=SectionLocation(section=heading)))
