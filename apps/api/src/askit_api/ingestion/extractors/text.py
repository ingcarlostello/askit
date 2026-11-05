from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.exceptions import NoExtractableTextError
from askit_api.ingestion.extractors.base import DocumentLocation, ExtractedBlock
from askit_api.ingestion.helpers import decode_text, normalize_text


class TextExtractor:
    """The whole file as one block; chunking splits it by paragraphs. Plain
    text has no titles, so citations name only the file (plan, 5.4)."""

    format_id: DocumentFormat = "txt"

    def extract(self, data: bytes) -> list[ExtractedBlock]:
        text = normalize_text(decode_text(data))
        if not text:
            raise NoExtractableTextError()
        return [ExtractedBlock(text=text, location=DocumentLocation())]
