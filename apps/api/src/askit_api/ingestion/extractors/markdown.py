import re
from typing import Final

from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.exceptions import NoExtractableTextError
from askit_api.ingestion.extractors.base import DocumentLocation, ExtractedBlock, SectionLocation
from askit_api.ingestion.helpers import decode_text, normalize_text

HEADING: Final = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
FENCE: Final = re.compile(r"^\s*(```|~~~)")


class MarkdownExtractor:
    """One block per heading; the heading is the citation title (plan, 5.4).
    Also what a pasted FAQ becomes."""

    format_id: DocumentFormat = "md"

    def extract(self, data: bytes) -> list[ExtractedBlock]:
        blocks: list[ExtractedBlock] = []
        heading: str | None = None
        lines: list[str] = []
        in_code = False
        for line in decode_text(data).splitlines():
            if FENCE.match(line):
                in_code = not in_code
            match = None if in_code else HEADING.match(line)
            if match:
                _close_section(blocks, heading, lines)
                heading, lines = match.group(1), [match.group(1)]
            else:
                lines.append(line)
        _close_section(blocks, heading, lines)

        if not blocks:
            raise NoExtractableTextError()
        return blocks


def _close_section(blocks: list[ExtractedBlock], heading: str | None, lines: list[str]) -> None:
    text = normalize_text("\n".join(lines))
    # A heading with nothing under it adds no information.
    if not text or (heading is not None and text == heading):
        return
    location = SectionLocation(section=heading) if heading else DocumentLocation()
    blocks.append(ExtractedBlock(text=text, location=location))
