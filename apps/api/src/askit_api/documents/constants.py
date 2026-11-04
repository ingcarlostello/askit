from datetime import timedelta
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

# Background processing (rules, 5; ADR 0003).
# A run still going after this long is taken for dead, e.g. by a restart.
STUCK_PROCESSING_AFTER: Final = timedelta(minutes=15)
# A queued document whose task never ran (lost in a restart), or that waits
# for another attempt after a passing failure.
STUCK_IN_QUEUE_AFTER: Final = timedelta(minutes=2)
# Runs of one version of a document before it ends in error.
MAX_PROCESSING_ATTEMPTS: Final = 3
# The error of a document that failed for reasons other than its content.
PROCESSING_FAILED: Final = "PROCESSING_FAILED"
