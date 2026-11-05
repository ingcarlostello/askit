"""One extractor per format. Adding a format is adding an extractor here; the
chunking and the query don't change (rules, 2)."""

from typing import Final

from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.extractors.base import DocumentExtractor, ExtractedBlock
from askit_api.ingestion.extractors.csv import CsvExtractor
from askit_api.ingestion.extractors.docx import DocxExtractor
from askit_api.ingestion.extractors.markdown import MarkdownExtractor
from askit_api.ingestion.extractors.pdf import PdfExtractor
from askit_api.ingestion.extractors.pptx import PptxExtractor
from askit_api.ingestion.extractors.text import TextExtractor
from askit_api.ingestion.extractors.xlsx import XlsxExtractor

EXTRACTORS: Final[dict[DocumentFormat, DocumentExtractor]] = {
    "pdf": PdfExtractor(),
    "docx": DocxExtractor(),
    "pptx": PptxExtractor(),
    "xlsx": XlsxExtractor(),
    "csv": CsvExtractor(),
    "md": MarkdownExtractor(),
    "txt": TextExtractor(),
}


def extract_blocks(document_format: DocumentFormat, data: bytes) -> list[ExtractedBlock]:
    """CPU-bound: callers in async code run it in a worker thread (rules, 5)."""
    return EXTRACTORS[document_format].extract(data)
