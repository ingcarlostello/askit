import pytest

from askit_api.core.errors import AppError
from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.exceptions import FileUnreadableError, NoExtractableTextError
from askit_api.ingestion.extractors import extract_blocks
from tests.ingestion.builders import (
    encrypt_pdf,
    make_docx,
    make_docx_with_a_title,
    make_pdf,
    make_pptx,
    make_xlsx,
)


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


def test_pdf_splits_a_page_at_its_titles_and_cites_the_page() -> None:
    pdf = make_pdf(
        [
            [
                "La Terraza: politicas",
                "Pagos",
                "Aceptamos efectivo y tarjetas.",
                "Mascotas",
                "Solo con correa.",
            ]
        ]
    )

    assert located("pdf", pdf) == [
        (
            {"kind": "page", "page": 1},
            "La Terraza: politicas\nPagos\nAceptamos efectivo y tarjetas.",
        ),
        ({"kind": "page", "page": 1}, "Mascotas\nSolo con correa."),
    ]


def test_pdf_joins_a_sentence_cut_by_the_width_of_the_page() -> None:
    pdf = make_pdf([["Solo se admiten perros", "de asistencia."]])

    assert located("pdf", pdf) == [
        ({"kind": "page", "page": 1}, "Solo se admiten perros de asistencia."),
    ]


def test_docx_skips_a_title_with_nothing_under_it() -> None:
    assert located("docx", make_docx_with_a_title()) == [
        ({"kind": "section", "section": "Horarios"}, "Horarios\nAbrimos a las 12."),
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


def test_markdown_takes_bold_lines_as_titles_and_drops_their_marks() -> None:
    data = (
        "# La Terraza: preguntas frecuentes\n\n"
        "**¿Abren los lunes?**\nNo, cerramos.\n\n"
        "**Mascotas:**\nSolo con correa.\n"
    ).encode()

    assert located("md", data) == [
        ({"kind": "section", "section": "¿Abren los lunes?"}, "¿Abren los lunes?\nNo, cerramos."),
        ({"kind": "section", "section": "Mascotas"}, "Mascotas\nSolo con correa."),
    ]


def test_markdown_takes_a_plain_question_above_its_answer_as_a_title() -> None:
    data = "¿Abren el 24?\nSí, de 12 a 18.\n\n¿Tienen wifi?\nSí, pide la clave.\n".encode()

    assert located("md", data) == [
        ({"kind": "section", "section": "¿Abren el 24?"}, "¿Abren el 24?\nSí, de 12 a 18."),
        ({"kind": "section", "section": "¿Tienen wifi?"}, "¿Tienen wifi?\nSí, pide la clave."),
    ]


def test_markdown_takes_a_short_plain_line_above_its_text_as_a_title() -> None:
    data = (
        "Horarios\nDe martes a domingo, de 12:00 a 23:00.\n"
        "Mascotas\nSí, en la terraza, siempre con correa.\n"
        "¿Dónde quedan?\nEn la calle 10 # 4-21.\n"
    ).encode()

    assert located("md", data) == [
        (
            {"kind": "section", "section": "Horarios"},
            "Horarios\nDe martes a domingo, de 12:00 a 23:00.",
        ),
        (
            {"kind": "section", "section": "Mascotas"},
            "Mascotas\nSí, en la terraza, siempre con correa.",
        ),
        (
            {"kind": "section", "section": "¿Dónde quedan?"},
            "¿Dónde quedan?\nEn la calle 10 # 4-21.",
        ),
    ]


def test_markdown_keeps_a_list_of_short_lines_whole() -> None:
    data = b"Postres\nTorta de zanahoria 12.000\nFlan de coco 10.000\n"

    assert located("md", data) == [
        ({"kind": "document"}, "Postres\nTorta de zanahoria 12.000\nFlan de coco 10.000"),
    ]


def test_markdown_puts_a_lone_line_above_the_first_title_in_that_section() -> None:
    data = "Preguntas frecuentes\n¿Abren los lunes?\nNo, cerramos.\n".encode()

    assert located("md", data) == [
        (
            {"kind": "section", "section": "¿Abren los lunes?"},
            "Preguntas frecuentes\n¿Abren los lunes?\nNo, cerramos.",
        ),
    ]


def test_markdown_drops_the_marks_of_bold_inside_a_line() -> None:
    data = b"# **Pagos**\nAceptamos **tarjetas** y efectivo.\n"

    assert located("md", data) == [
        ({"kind": "section", "section": "Pagos"}, "Pagos\nAceptamos tarjetas y efectivo."),
    ]


@pytest.mark.parametrize(
    "ending",
    [
        pytest.param("**Cerrado los lunes**", id="bold-line"),
        pytest.param("¿Alguna otra pregunta?", id="question"),
    ],
)
def test_markdown_keeps_a_last_line_with_nothing_below_in_its_section(ending: str) -> None:
    data = f"# Horarios\nDe 12 a 23.\n\n{ending}\n".encode()

    assert located("md", data) == [
        (
            {"kind": "section", "section": "Horarios"},
            f"Horarios\nDe 12 a 23.\n\n{ending.strip('*')}",
        ),
    ]


def test_markdown_does_not_take_a_bold_line_above_a_heading_as_a_title() -> None:
    assert located("md", b"**Aviso**\n\n# Horarios\nDe 12 a 23.\n") == [
        ({"kind": "section", "section": "Horarios"}, "Aviso\nHorarios\nDe 12 a 23."),
    ]


def test_markdown_keeps_bold_lines_in_a_row_as_text() -> None:
    assert located("md", b"**Cerrado los lunes**\n**Abierto los martes**\n") == [
        ({"kind": "document"}, "Cerrado los lunes\nAbierto los martes"),
    ]


def test_markdown_leaves_code_untouched() -> None:
    data = "# Pedidos\n```\n**¿literal?**\nsí\n```\n".encode()

    assert located("md", data) == [
        ({"kind": "section", "section": "Pedidos"}, "Pedidos\n```\n**¿literal?**\nsí\n```"),
    ]


def test_markdown_gives_one_block_per_paragraph_without_titles() -> None:
    assert located("md", b"Abrimos a las 12.\n\nCerramos a las 23.\n") == [
        ({"kind": "document"}, "Abrimos a las 12."),
        ({"kind": "document"}, "Cerramos a las 23."),
    ]


def test_text_gives_one_block_per_paragraph_without_titles() -> None:
    assert located("txt", b"Abrimos   los martes.\n\n\n\nCerramos los lunes.") == [
        ({"kind": "document"}, "Abrimos los martes."),
        ({"kind": "document"}, "Cerramos los lunes."),
    ]


def test_text_cites_the_section_of_a_line_that_reads_as_a_title() -> None:
    assert located("txt", b"Pagos\nAceptamos tarjetas.\n\nDe 12 a 23.") == [
        ({"kind": "section", "section": "Pagos"}, "Pagos\nAceptamos tarjetas.\n\nDe 12 a 23."),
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
