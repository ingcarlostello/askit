import io

from pypdf import PdfReader
from pypdf.errors import PyPdfError

from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.exceptions import FileUnreadableError, NoExtractableTextError
from askit_api.ingestion.extractors.base import ExtractedBlock, PageLocation
from askit_api.ingestion.helpers import normalize_text
from askit_api.ingestion.sections import join_wrapped_lines, split_sections


class PdfExtractor:
    """One block per section of each page with text; the page goes in the citation."""

    format_id: DocumentFormat = "pdf"

    def extract(self, data: bytes) -> list[ExtractedBlock]:
        try:
            reader = PdfReader(io.BytesIO(data))
            # Some PDFs are encrypted with an empty password and open anyway.
            if reader.is_encrypted and not reader.decrypt(""):
                raise FileUnreadableError()
            pages = [normalize_text(page.extract_text() or "") for page in reader.pages]
        except (PyPdfError, ValueError, KeyError, TypeError) as error:
            raise FileUnreadableError() from error

        blocks = [
            ExtractedBlock(text=section.text, location=PageLocation(page=number))
            for number, text in enumerate(pages, start=1)
            for section in split_sections(join_wrapped_lines(text))
        ]
        if not blocks:
            # A scanned PDF: only images, and there is no OCR in the MVP.
            raise NoExtractableTextError()
        return blocks
