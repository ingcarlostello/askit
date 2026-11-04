import pytest

from askit_api.core.errors import AppError
from askit_api.ingestion.detection import OLE2_MAGIC, detect_format
from askit_api.ingestion.exceptions import (
    ContentMismatchError,
    FileUnreadableError,
    UnsupportedFormatError,
)
from tests.ingestion.builders import make_docx, make_pdf, make_pptx, make_xlsx

PDF = make_pdf([["Paella 18 USD"]])
DOCX = make_docx()


@pytest.mark.parametrize(
    ("file_name", "data", "expected"),
    [
        ("Carta Primavera.PDF", PDF, "pdf"),
        ("alergenos.docx", DOCX, "docx"),
        ("eventos.pptx", make_pptx(), "pptx"),
        ("platos.xlsx", make_xlsx(), "xlsx"),
        ("precios.csv", b"Plato;Precio\nPaella;18 USD\n", "csv"),
        ("faq.md", b"# Horarios\nDe 12 a 23.", "md"),
        ("notas.txt", "Abrimos los martes.".encode("cp1252"), "txt"),
    ],
)
def test_detects_each_supported_format(file_name: str, data: bytes, expected: str) -> None:
    assert detect_format(file_name, data) == expected


@pytest.mark.parametrize(
    ("file_name", "data", "error"),
    [
        pytest.param("carta-antigua.doc", b"anything", UnsupportedFormatError, id="old-word"),
        pytest.param(
            "carta.docx", OLE2_MAGIC + b"\x00" * 64, UnsupportedFormatError, id="renamed-old-word"
        ),
        pytest.param("setup.exe", b"MZ", UnsupportedFormatError, id="not-a-document"),
        pytest.param("sin-extension", b"text", UnsupportedFormatError, id="no-extension"),
        pytest.param("carta.pdf", DOCX, ContentMismatchError, id="word-named-pdf"),
        pytest.param("platos.xlsx", DOCX, ContentMismatchError, id="word-named-excel"),
        pytest.param("notas.txt", PDF, ContentMismatchError, id="pdf-named-text"),
        pytest.param("datos.csv", b"\x00\x01binary", ContentMismatchError, id="binary-named-csv"),
        pytest.param("carta.docx", b"PK\x03\x04broken", FileUnreadableError, id="damaged-word"),
    ],
)
def test_rejects_files_whose_extension_or_content_is_wrong(
    file_name: str, data: bytes, error: type[AppError]
) -> None:
    with pytest.raises(error):
        detect_format(file_name, data)
