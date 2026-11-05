import io
import zipfile
from pathlib import PurePath
from typing import Final

from askit_api.ingestion.constants import (
    FORMAT_BY_EXTENSION,
    LEGACY_OFFICE_EXTENSIONS,
    TEXT_SNIFF_BYTES,
    DocumentFormat,
)
from askit_api.ingestion.exceptions import (
    ContentMismatchError,
    FileUnreadableError,
    UnsupportedFormatError,
)
from askit_api.ingestion.helpers import decode_text

PDF_MAGIC: Final = b"%PDF-"
ZIP_MAGIC: Final = b"PK\x03\x04"
# Old binary Office files (.doc, .xls, .ppt), whatever their extension says.
OLE2_MAGIC: Final = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
# The folder each modern Office format keeps its content in.
OFFICE_FOLDER: Final[dict[DocumentFormat, str]] = {"docx": "word/", "pptx": "ppt/", "xlsx": "xl/"}


def detect_format(file_name: str, data: bytes) -> DocumentFormat:
    """The format of an upload, checked by extension AND by real content
    (rules, 16): a renamed file is rejected instead of misread."""
    extension = PurePath(file_name).suffix.lower()
    if extension in LEGACY_OFFICE_EXTENSIONS or data.startswith(OLE2_MAGIC):
        raise UnsupportedFormatError({"extension": extension})
    claimed = FORMAT_BY_EXTENSION.get(extension)
    if claimed is None:
        raise UnsupportedFormatError({"extension": extension})
    if not _content_matches(claimed, data):
        raise ContentMismatchError({"extension": extension})
    return claimed


def _content_matches(claimed: DocumentFormat, data: bytes) -> bool:
    if claimed == "pdf":
        return data.startswith(PDF_MAGIC)
    if claimed in OFFICE_FOLDER:
        return data.startswith(ZIP_MAGIC) and _zip_has_folder(data, OFFICE_FOLDER[claimed])
    try:
        decode_text(data[:TEXT_SNIFF_BYTES])
    except ContentMismatchError:
        return False
    return not data.startswith((PDF_MAGIC, ZIP_MAGIC))


def _zip_has_folder(data: bytes, folder: str) -> bool:
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            return any(name.startswith(folder) for name in archive.namelist())
    except zipfile.BadZipFile as error:
        # It is an Office file, but a damaged one.
        raise FileUnreadableError() from error
