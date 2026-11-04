import io
import zipfile

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.exceptions import FileUnreadableError, NoExtractableTextError
from askit_api.ingestion.extractors.base import ExtractedBlock, RowLocation
from askit_api.ingestion.helpers import row_to_text


class XlsxExtractor:
    """One block per row, with the column names repeated (plan, 5.4). The first
    non-empty row of each sheet holds the headers."""

    format_id: DocumentFormat = "xlsx"

    def extract(self, data: bytes) -> list[ExtractedBlock]:
        try:
            # data_only: the values formulas computed, not the formulas.
            workbook = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        except (InvalidFileException, zipfile.BadZipFile, KeyError, ValueError) as error:
            raise FileUnreadableError() from error

        blocks: list[ExtractedBlock] = []
        try:
            for sheet in workbook.worksheets:
                headers: list[str] | None = None
                for number, values in enumerate(sheet.iter_rows(values_only=True), start=1):
                    if all(value is None or str(value).strip() == "" for value in values):
                        continue
                    if headers is None:
                        headers = ["" if value is None else str(value) for value in values]
                        continue
                    text = row_to_text(headers, values)
                    if text:
                        location = RowLocation(sheet=sheet.title, row=number)
                        blocks.append(ExtractedBlock(text=text, location=location))
        finally:
            workbook.close()

        if not blocks:
            raise NoExtractableTextError()
        return blocks
