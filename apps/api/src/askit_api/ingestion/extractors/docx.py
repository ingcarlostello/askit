import io
import zipfile

from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from docx.table import Table
from docx.text.paragraph import Paragraph

from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.exceptions import FileUnreadableError, NoExtractableTextError
from askit_api.ingestion.extractors.base import DocumentLocation, ExtractedBlock, SectionLocation
from askit_api.ingestion.helpers import normalize_text, table_to_lines


class DocxExtractor:
    """One block per heading section; tables become text (plan, 5.4)."""

    format_id: DocumentFormat = "docx"

    def extract(self, data: bytes) -> list[ExtractedBlock]:
        try:
            document = Document(io.BytesIO(data))
        except (PackageNotFoundError, zipfile.BadZipFile, KeyError, ValueError) as error:
            raise FileUnreadableError() from error

        blocks: list[ExtractedBlock] = []
        heading: str | None = None
        lines: list[str] = []
        for item in document.iter_inner_content():
            if isinstance(item, Paragraph) and _is_heading(item) and item.text.strip():
                _close_section(blocks, heading, lines)
                heading, lines = item.text.strip(), [item.text.strip()]
            elif isinstance(item, Paragraph):
                lines.append(item.text)
            elif isinstance(item, Table):
                lines.extend(
                    table_to_lines([[cell.text for cell in row.cells] for row in item.rows])
                )
        _close_section(blocks, heading, lines)

        if not blocks:
            raise NoExtractableTextError()
        return blocks


def _is_heading(paragraph: Paragraph) -> bool:
    style = paragraph.style.name if paragraph.style is not None else ""
    return style.startswith(("Heading", "Title"))


def _close_section(blocks: list[ExtractedBlock], heading: str | None, lines: list[str]) -> None:
    text = normalize_text("\n".join(lines))
    # A heading with nothing under it adds no information.
    if not text or text == heading:
        return
    location = SectionLocation(section=heading) if heading else DocumentLocation()
    blocks.append(ExtractedBlock(text=text, location=location))
