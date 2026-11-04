from uuid import UUID

import pytest

from askit_api.documents.helpers import clean_file_name, storage_key


def test_the_storage_key_uses_ids_never_the_file_name() -> None:
    business_id = UUID("00000000-0000-0000-0000-00000000000a")
    document_id = UUID("00000000-0000-0000-0000-00000000000d")

    assert storage_key(business_id, document_id) == (
        "businesses/00000000-0000-0000-0000-00000000000a"
        "/documents/00000000-0000-0000-0000-00000000000d"
    )


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("C:\\fakepath\\Carta Primavera.pdf", "Carta Primavera.pdf"),
        ("../../etc/passwd.txt", "passwd.txt"),
        ("  menú\tdel\x00 día.md ", "menú del día.md"),
        ("a" * 300 + ".pdf", "a" * 251 + ".pdf"),
        ("..", None),
        ("   ", None),
        (None, None),
    ],
)
def test_cleans_the_file_name_the_browser_sends(raw: str | None, expected: str | None) -> None:
    assert clean_file_name(raw) == expected
