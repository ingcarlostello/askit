from typing import Final

from askit_api.ingestion.constants import DocumentFormat

# Voyage voyage-4's default output size (plan, Phase 4). The `vector` column
# has a fixed size: changing it means a migration and re-embedding every chunk.
EMBEDDING_DIMENSIONS: Final = 1024

FILE_NAME_MAX_LENGTH: Final = 255
ERROR_CODE_MAX_LENGTH: Final = 50
EMBEDDING_MODEL_MAX_LENGTH: Final = 50

BYTES_PER_MB: Final = 1024 * 1024

# A pasted text (usually an FAQ) is stored as Markdown, so each heading or
# question becomes a chunk with a clear title (plan, 5.4).
PASTE_TITLE_MAX_LENGTH: Final = 120
PASTE_TEXT_MAX_CHARS: Final = 200_000

# How each format's original is labelled in R2.
CONTENT_TYPES: Final[dict[DocumentFormat, str]] = {
    "pdf": "application/pdf",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "csv": "text/csv; charset=utf-8",
    "md": "text/markdown; charset=utf-8",
    "txt": "text/plain; charset=utf-8",
}
