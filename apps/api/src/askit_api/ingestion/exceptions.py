"""Expected ingestion errors. Each code is stored on the document (or returned on
upload) and translated by the web (rules, 15)."""

from askit_api.core.errors import AppError


class UnsupportedFormatError(AppError):
    """Not one of the 7 formats, e.g. an old .doc (plan, 5.4)."""

    code = "UNSUPPORTED_FORMAT"
    status_code = 422


class ContentMismatchError(AppError):
    """The content isn't what the extension says (e.g. a renamed file)."""

    code = "CONTENT_MISMATCH"
    status_code = 422


class FileUnreadableError(AppError):
    """Damaged, or protected with a password."""

    code = "FILE_UNREADABLE"
    status_code = 422


class NoExtractableTextError(AppError):
    """No text to index, e.g. a scanned PDF (no OCR in the MVP) or an empty file."""

    code = "NO_EXTRACTABLE_TEXT"
    status_code = 422
