from typing import Final, Literal

type DocumentFormat = Literal["pdf", "docx", "pptx", "xlsx", "csv", "md", "txt"]

# The extensions Askit accepts, and the format each one claims (plan, 5.4).
FORMAT_BY_EXTENSION: Final[dict[str, DocumentFormat]] = {
    ".pdf": "pdf",
    ".docx": "docx",
    ".pptx": "pptx",
    ".xlsx": "xlsx",
    ".csv": "csv",
    ".md": "md",
    ".txt": "txt",
}
# Old Office formats: outside the MVP; the owner saves them as .docx/.xlsx/.pptx.
LEGACY_OFFICE_EXTENSIONS: Final = (".doc", ".xls", ".ppt")

# Starting values; Phase 7 measures them against the evaluation set (plan, 5.4).
CHUNK_MAX_CHARS: Final = 1500
CHUNK_OVERLAP_CHARS: Final = 200

# How much of a text file is checked to tell text from binary.
TEXT_SNIFF_BYTES: Final = 8192
