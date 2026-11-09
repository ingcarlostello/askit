import pytest

from askit_api.ingestion.sections import Section, join_wrapped_lines, split_sections


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param(
            "Mascotas\nSolo con correa.\nPagos\nAceptamos tarjetas.",
            [
                Section("Mascotas", "Mascotas\nSolo con correa."),
                Section("Pagos", "Pagos\nAceptamos tarjetas."),
            ],
            id="short-lines-above-sentences",
        ),
        pytest.param(
            "Alérgenos\n\u2013 Indicamos el gluten.",
            [Section("Alérgenos", "Alérgenos\n\u2013 Indicamos el gluten.")],
            id="above-a-bullet",
        ),
        pytest.param(
            "Horario\nLunes: cerrado",
            [Section("Horario", "Horario\nLunes: cerrado")],
            id="above-a-label-and-value",
        ),
        pytest.param(
            "¿Abren los lunes?\nNo, cerramos",
            [Section("¿Abren los lunes?", "¿Abren los lunes?\nNo, cerramos")],
            id="question-above-its-answer",
        ),
        pytest.param(
            "Pagos\nAceptamos tarjetas.\n\nNo aceptamos cheques.",
            [Section("Pagos", "Pagos\nAceptamos tarjetas.\n\nNo aceptamos cheques.")],
            id="a-title-keeps-its-paragraphs",
        ),
    ],
)
def test_a_line_that_reads_as_a_title_starts_a_section(text: str, expected: list[Section]) -> None:
    assert split_sections(text) == expected


def test_a_lone_line_before_the_first_title_stays_with_that_section() -> None:
    assert split_sections("La Terraza: políticas\nPagos\nAceptamos tarjetas.") == [
        Section("Pagos", "La Terraza: políticas\nPagos\nAceptamos tarjetas."),
    ]


def test_paragraphs_without_titles_are_sections_of_their_own() -> None:
    assert split_sections("Abrimos a las 12.\n\nCerramos a las 23.") == [
        Section(None, "Abrimos a las 12."),
        Section(None, "Cerramos a las 23."),
    ]


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("Paella 18 USD\nGazpacho 9 USD\nFlan 5 USD", id="a-price-list"),
        pytest.param("Abrimos a las 12.\nHasta pronto", id="a-last-line-with-nothing-below"),
        pytest.param("Abrimos a las 12.\nCerramos a las 23.", id="sentences"),
        pytest.param("- Paella\nCon mariscos.", id="a-bullet"),
    ],
)
def test_a_text_without_titles_stays_whole(text: str) -> None:
    assert split_sections(text) == [Section(None, text)]


def test_only_the_last_of_several_questions_in_a_row_is_a_title() -> None:
    assert split_sections("¿Abren?\n¿A qué hora?\nDe 12 a 18.") == [
        Section(None, "¿Abren?"),
        Section("¿A qué hora?", "¿A qué hora?\nDe 12 a 18."),
    ]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param(
            "solo se admiten perros\nde asistencia.",
            "solo se admiten perros de asistencia.",
            id="a-sentence-cut-by-the-page-width",
        ),
        pytest.param(
            "tacos y ensaladas;\nestán en la carta.",
            "tacos y ensaladas; están en la carta.",
            id="after-a-semicolon",
        ),
        pytest.param("Abrimos a las 12.\ncerramos tarde.", None, id="after-a-full-stop"),
        pytest.param("Pagos\nAceptamos tarjetas.", None, id="before-a-capital"),
        pytest.param("Abrimos\n\ncerramos", None, id="across-a-blank-line"),
    ],
)
def test_join_wrapped_lines(text: str, expected: str | None) -> None:
    assert join_wrapped_lines(text) == (expected or text)
