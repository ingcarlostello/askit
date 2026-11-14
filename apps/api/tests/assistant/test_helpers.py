import pytest

from askit_api.assistant.helpers import has_repeated_questions, is_contact_value, owner_text
from askit_api.chat.constants import ContactKind


def test_a_text_is_trimmed_and_composed() -> None:
    # "é" written as "e" and a combining accent becomes one character.
    assert owner_text("  Cafe\u0301 Central \n", max_chars=60) == "Café Central"


@pytest.mark.parametrize("blank", ["", "   ", "\n\t"])
def test_a_blank_text_is_none(blank: str) -> None:
    assert owner_text(blank, max_chars=60) is None


def test_a_text_over_its_limit_is_rejected() -> None:
    assert owner_text("a" * 60, max_chars=60) == "a" * 60
    with pytest.raises(ValueError, match="longer than 60"):
        owner_text("a" * 61, max_chars=60)


@pytest.mark.parametrize(
    "hidden",
    [
        "La\tTerraza",  # a tab
        "La\nTerraza",  # a line break in a one-line text
        "La \u202eazarreT",  # a bidi override, which shows the text reversed
        "La\u200bTerraza",  # a zero-width space
        "\ufeffLa Terraza",  # a byte order mark
        "La\u2028Terraza",  # a line separator
    ],
)
def test_a_hidden_character_is_rejected(hidden: str) -> None:
    with pytest.raises(ValueError, match="hidden characters"):
        owner_text(hidden, max_chars=60)


def test_a_greeting_keeps_its_line_breaks() -> None:
    greeting = owner_text(
        "¡Hola!\r\nPregúntame lo que quieras.", max_chars=300, allows_line_breaks=True
    )

    assert greeting == "¡Hola!\nPregúntame lo que quieras."


def test_emoji_joined_by_the_zero_width_joiner_are_kept() -> None:
    chef = "\U0001f468\u200d\U0001f373"

    assert owner_text(f"Cocina de la casa {chef}", max_chars=60) == f"Cocina de la casa {chef}"


@pytest.mark.parametrize(
    ("kind", "value"),
    [
        ("whatsapp", "+57 300 000 0000"),
        ("whatsapp", "+573000000000"),
        ("phone", "+57 (607) 000-0000"),
        ("phone", "+1 212.555.0100"),
        ("email", "hola@laterraza.example"),
        ("url", "https://laterraza.example/contacto"),
        ("url", "http://laterraza.example"),
    ],
)
def test_accepts_what_each_kind_asks_for(kind: ContactKind, value: str) -> None:
    assert is_contact_value(kind, value)


@pytest.mark.parametrize(
    ("kind", "value"),
    [
        ("whatsapp", "300 000 0000"),  # no country code
        ("whatsapp", "+57 300"),  # too few digits
        ("phone", "+57 300 000 0000 0000"),  # more than 15 digits
        ("phone", "+57 300 000 000a"),
        ("email", "hola@"),
        ("email", "+57 300 000 0000"),
        ("url", "laterraza.example"),  # no scheme
        ("url", "ftp://laterraza.example"),
        ("url", "https://"),
    ],
)
def test_rejects_what_its_kind_doesnt_ask_for(kind: ContactKind, value: str) -> None:
    assert not is_contact_value(kind, value)


@pytest.mark.parametrize(
    ("questions", "is_repeated"),
    [
        ([("Hours?", "¿Horario?"), ("Parking?", "¿Parqueadero?")], False),
        ([("Hours?", "¿Horario?"), ("HOURS?", "¿Abren hoy?")], True),
        # Without an English version, the Spanish one shows to English visitors.
        ([("¿Horario?", None), (None, "¿horario?")], True),
        ([("Hours?", None), (None, "¿Horario?")], False),
    ],
)
def test_finds_two_questions_that_read_the_same_as_a_visitor_sees_them(
    questions: list[tuple[str | None, str | None]], is_repeated: bool
) -> None:
    assert has_repeated_questions(questions) is is_repeated
