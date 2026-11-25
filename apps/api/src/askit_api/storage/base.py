from typing import Protocol


class FileStorage(Protocol):
    """The private bucket that keeps each document's original, so it can be
    re-indexed later (rules, 16). Keys come from documents.helpers.storage_key,
    never from a file name."""

    async def put(self, key: str, data: bytes, content_type: str) -> None: ...

    async def get(self, key: str) -> bytes: ...

    async def delete(self, key: str) -> None: ...

    async def delete_prefix(self, prefix: str) -> int:
        """Deletes every object under `prefix` and returns how many there were.
        Running it again finds none."""
        ...
