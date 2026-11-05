import io
import zipfile

from pptx import Presentation
from pptx.exc import PackageNotFoundError
from pptx.shapes.base import BaseShape

from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.exceptions import FileUnreadableError, NoExtractableTextError
from askit_api.ingestion.extractors.base import ExtractedBlock, SlideLocation
from askit_api.ingestion.helpers import normalize_text, table_to_lines


class PptxExtractor:
    """One block per slide: title, text, tables and speaker notes (plan, 5.4)."""

    format_id: DocumentFormat = "pptx"

    def extract(self, data: bytes) -> list[ExtractedBlock]:
        try:
            presentation = Presentation(io.BytesIO(data))
        except (PackageNotFoundError, zipfile.BadZipFile, KeyError, ValueError) as error:
            raise FileUnreadableError() from error

        blocks: list[ExtractedBlock] = []
        for number, slide in enumerate(presentation.slides, start=1):
            parts = [text for shape in slide.shapes for text in _shape_texts(shape)]
            if slide.has_notes_slide and slide.notes_slide.notes_text_frame is not None:
                parts.append(slide.notes_slide.notes_text_frame.text)
            text = normalize_text("\n".join(parts))
            if text:
                blocks.append(ExtractedBlock(text=text, location=SlideLocation(slide=number)))

        if not blocks:
            raise NoExtractableTextError()
        return blocks


def _shape_texts(shape: BaseShape) -> list[str]:
    if shape.has_text_frame:
        return [shape.text_frame.text]  # type: ignore[attr-defined]  # has_text_frame checked
    if shape.has_table:
        table = shape.table  # type: ignore[attr-defined]  # has_table checked
        return table_to_lines([[cell.text for cell in row.cells] for row in table.rows])
    return []
