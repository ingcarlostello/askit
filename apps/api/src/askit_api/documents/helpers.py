import re
from pathlib import PureWindowsPath
from typing import Final
from uuid import UUID

from askit_api.documents.constants import FILE_NAME_MAX_LENGTH

_CONTROL_CHARACTERS: Final = re.compile(r"[\x00-\x1f\x7f]")
_SPACES: Final = re.compile(r"\s+")


def storage_key(business_id: UUID, document_id: UUID) -> str:
    """Where a document's original lives in R2: by ids, never by file name (rules, 16)."""
    return f"{storage_prefix(business_id)}documents/{document_id}"


def storage_prefix(business_id: UUID) -> str:
    """Everything a business keeps in R2, which deleting it empties (rules, 16)."""
    return f"businesses/{business_id}/"


def clean_file_name(raw: str | None) -> str | None:
    """The name to show for an upload: no folders (browsers may send a full
    path), no control characters, at most 255 characters with its extension
    kept. None when nothing usable is left."""
    if raw is None:
        return None
    # PureWindowsPath splits on both "\" and "/".
    name = _SPACES.sub(" ", _CONTROL_CHARACTERS.sub(" ", PureWindowsPath(raw).name)).strip()
    if not name or name in {".", ".."}:
        return None
    if len(name) <= FILE_NAME_MAX_LENGTH:
        return name
    path = PureWindowsPath(name)
    return path.stem[: FILE_NAME_MAX_LENGTH - len(path.suffix)] + path.suffix
