from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.exceptions import NoExtractableTextError
from askit_api.ingestion.extractors.base import DocumentLocation, ExtractedBlock, SectionLocation
from askit_api.ingestion.helpers import decode_text, normalize_text
from askit_api.ingestion.sections import split_sections


class TextExtractor:
    """One block per line that reads as a title or, without any, per paragraph.
    The citation names the title, or only the file when there is none."""

    format_id: DocumentFormat = "txt"

    def extract(self, data: bytes) -> list[ExtractedBlock]:
        text = normalize_text(decode_text(data))
        if not text:
            raise NoExtractableTextError()
        return [
            ExtractedBlock(
                text=section.text,
                location=SectionLocation(section=section.title)
                if section.title
                else DocumentLocation(),
            )
            for section in split_sections(text)
        ]
