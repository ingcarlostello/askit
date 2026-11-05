"""Expected errors of the documents feature (rules, 15). The format errors of
an upload come from askit_api.ingestion.exceptions."""

from askit_api.core.errors import AppError


class DocumentNotFoundError(AppError):
    """Unknown id, or a document of another business (indistinguishable on purpose)."""

    code = "DOCUMENT_NOT_FOUND"
    status_code = 404


class EmptyFileError(AppError):
    code = "EMPTY_FILE"
    status_code = 422


class InvalidFileNameError(AppError):
    code = "INVALID_FILE_NAME"
    status_code = 422


class StorageLimitReachedError(AppError):
    """The upload would take the account past its storage (plan, 10.3)."""

    code = "STORAGE_LIMIT_REACHED"
    status_code = 409

    def __init__(self, used_bytes: int, limit_bytes: int) -> None:
        super().__init__({"used_bytes": used_bytes, "limit_bytes": limit_bytes})
