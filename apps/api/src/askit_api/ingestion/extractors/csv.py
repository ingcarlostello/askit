import csv
import io
from typing import Final

from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.exceptions import FileUnreadableError, NoExtractableTextError
from askit_api.ingestion.extractors.base import ExtractedBlock, RowLocation
from askit_api.ingestion.helpers import decode_text, row_to_text

# Excel in Spanish saves CSV with ";"; tabs come from copy-paste.
DELIMITERS: Final = ",;\t"


class CsvExtractor:
    """Same as Excel: one block per row with its column names (plan, 5.4)."""

    format_id: DocumentFormat = "csv"

    def extract(self, data: bytes) -> list[ExtractedBlock]:
        text = decode_text(data)
        try:
            dialect = csv.Sniffer().sniff(text[:4096], delimiters=DELIMITERS)
            delimiter = dialect.delimiter
        except csv.Error:
            delimiter = ","

        blocks: list[ExtractedBlock] = []
        headers: list[str] | None = None
        try:
            for number, values in enumerate(csv.reader(io.StringIO(text), delimiter=delimiter), 1):
                if not any(value.strip() for value in values):
                    continue
                if headers is None:
                    headers = values
                    continue
                row_text = row_to_text(headers, values)
                if row_text:
                    location = RowLocation(row=number)
                    blocks.append(ExtractedBlock(text=row_text, location=location))
        except csv.Error as error:
            raise FileUnreadableError() from error

        if not blocks:
            raise NoExtractableTextError()
        return blocks
