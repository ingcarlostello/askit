import pytest

from askit_api.core.errors import AppError
from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.exceptions import FileUnreadableError, NoExtractableTextError
from askit_api.ingestion.extractors import extract_blocks
from tests.ingestion.builders import encrypt_pdf, make_docx, make_pdf, make_pptx, make_xlsx


def located(document_format: DocumentFormat, data: bytes) -> list[tuple[dict[str, object], str]]:
    return [
        (block.location.model_dump(), block.text) for block in extract_blocks(document_format, data)
    ]


def test_pdf_gives_one_block_per_page_with_text() -> None:
    pdf = make_pdf([["Carta de primavera", "Paella 18 USD"], [], ["Postres"]])

    assert located("pdf", pdf) == [
        ({"kind": "page", "page": 1}, "Carta de primavera\nPaella 18 USD"),
        ({"kind": "page", "page": 3}, "Postres"),
    ]


def test_docx_gives_one_block_per_heading_and_turns_tables_into_text() -> None:
    assert located("docx", make_docx()) == [
        ({"kind": "document"}, "La Terraza, cocina mediterránea."),
        (
            {"kind": "section", "section": "Horarios"},
            "Horarios\nAbrimos de martes a domingo, de 12:00 a 23:00.",
        ),
        (
            {"kind": "section", "section": "Carta"},
            "Carta\nPlato: Paella · Precio: 18 USD\nPlato: Gazpacho",
        ),
    ]


def test_pptx_gives_one_block_per_slide_with_its_notes() -> None:
    assert located("pptx", make_pptx()) == [
        (
            {"kind": "slide", "slide": 1},
            "Eventos privados\nSalón para 40 personas.\nReserva con una semana de anticipación.",
        ),
    ]


def test_xlsx_gives_one_block_per_row_with_the_column_names() -> None:
    assert located("xlsx", make_xlsx()) == [
        (
            {"kind": "row", "sheet": "Platos", "row": 2},
            "Plato: Paella · Precio: 18 USD · Alérgenos: Mariscos",
        ),
        ({"kind": "row", "sheet": "Platos", "row": 4}, "Plato: Gazpacho · Precio: 9 USD"),
        ({"kind": "row", "sheet": "Vinos", "row": 2}, "Vino: Rioja · Copa: 7 USD"),
    ]


def test_csv_detects_the_semicolon_and_reads_windows_text() -> None:
    data = "Plato;Precio\n\nPaella;18 USD\nTortilla española;8 USD\n".encode("cp1252")

    assert located("csv", data) == [
        ({"kind": "row", "sheet": None, "row": 3}, "Plato: Paella · Precio: 18 USD"),
        ({"kind": "row", "sheet": None, "row": 4}, "Plato: Tortilla española · Precio: 8 USD"),
    ]


def test_markdown_gives_one_block_per_heading_and_ignores_code() -> None:
    data = (
        "Bienvenidos.\n\n# Horarios\nDe 12 a 23.\n\n## Vacío\n\n"
        "## Pedidos\n```\n# no es un título\n```\n"
    ).encode()

    assert located("md", data) == [
        ({"kind": "document"}, "Bienvenidos."),
        ({"kind": "section", "section": "Horarios"}, "Horarios\nDe 12 a 23."),
        ({"kind": "section", "section": "Pedidos"}, "Pedidos\n```\n# no es un título\n```"),
    ]


def test_text_gives_the_whole_file_as_one_block() -> None:
    assert located("txt", b"Abrimos   los martes.\n\n\n\nCerramos los lunes.") == [
        ({"kind": "document"}, "Abrimos los martes.\n\nCerramos los lunes."),
    ]


@pytest.mark.parametrize(
    ("document_format", "data", "error"),
    [
        pytest.param("pdf", make_pdf([[], []]), NoExtractableTextError, id="scanned-pdf"),
        pytest.param("pdf", encrypt_pdf(make_pdf([["x"]])), FileUnreadableError, id="pdf-password"),
        pytest.param("pdf", b"%PDF-1.4 broken", FileUnreadableError, id="damaged-pdf"),
        pytest.param("docx", make_docx()[:200], FileUnreadableError, id="damaged-docx"),
        pytest.param("xlsx", make_xlsx()[:200], FileUnreadableError, id="damaged-xlsx"),
        pytest.param("txt", b"  \n\n  ", NoExtractableTextError, id="empty-text"),
        pytest.param("csv", b"Plato;Precio\n", NoExtractableTextError, id="headers-only-csv"),
    ],
)
def test_reports_why_a_file_cannot_be_indexed(
    document_format: DocumentFormat, data: bytes, error: type[AppError]
) -> None:
    with pytest.raises(error):
        extract_blocks(document_format, data)
