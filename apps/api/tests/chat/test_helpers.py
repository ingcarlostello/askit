from uuid import uuid4

import pytest

from askit_api.chat.constants import REFUSALS
from askit_api.chat.helpers import (
    CheckedAnswer,
    build_user_message,
    check_answer,
    describe_location,
    find_quote,
    refusal_text,
)
from askit_api.chat.schemas import ModelAnswer, ModelCitation
from askit_api.core.i18n import Locale
from askit_api.retrieval.repository import RetrievedChunk

GARDEN = "Del huerto. Platos sin carne: risotto de hongos y lasaña de berenjena."
HOURS = "Horario. De martes a domingo, de 12:00 a 23:00 (cocina hasta 22:30)."


def answer(*citations: tuple[int, str], answerable: bool = True, text: str = "Sí.") -> ModelAnswer:
    return ModelAnswer(
        language="es",
        answerable=answerable,
        answer=text,
        citations=[ModelCitation(passage=number, quote=quote) for number, quote in citations],
    )


def test_finds_a_quote_even_with_other_spacing() -> None:
    assert find_quote(GARDEN, "risotto de hongos") == "risotto de hongos"
    assert find_quote(GARDEN, "Platos  sin\ncarne:") == "Platos sin carne:"
    assert find_quote(HOURS, "de 12:00 a 23:00 (cocina hasta 22:30).") is not None


@pytest.mark.parametrize("quote", ["paella", "", "   ", "Risotto de hongos"])
def test_a_quote_that_isnt_in_the_passage_finds_nothing(quote: str) -> None:
    assert find_quote(GARDEN, quote) is None


def test_accepts_an_answer_that_cites_its_passages() -> None:
    checked = check_answer(answer((1, "risotto de hongos"), (2, "abre a las 9")), [GARDEN, HOURS])

    assert checked == CheckedAnswer(answer="Sí.", quotes={0: "risotto de hongos", 1: None})


@pytest.mark.parametrize(
    ("model_answer", "reason"),
    [
        (answer((1, "risotto de hongos"), answerable=False), "NOT_ANSWERABLE"),
        (answer((1, "risotto de hongos"), text="  "), "NOT_ANSWERABLE"),
        (answer(), "NO_CITATION"),
        (answer((3, "risotto de hongos")), "INVENTED_CITATION"),
        (answer((0, "risotto de hongos")), "INVENTED_CITATION"),
        (answer((1, "risotto de hongos"), (5, "x")), "INVENTED_CITATION"),
    ],
)
def test_turns_into_the_refusal_an_answer_without_valid_citations(
    model_answer: ModelAnswer, reason: str
) -> None:
    assert check_answer(model_answer, [GARDEN, HOURS]) == reason


@pytest.mark.parametrize("locale", ["en", "es"])
def test_the_refusal_is_in_the_given_language_and_stable(locale: Locale) -> None:
    text = refusal_text(locale, "¿Tienen parqueadero?")

    assert text in REFUSALS[locale]
    assert refusal_text(locale, "¿Tienen parqueadero?") == text


@pytest.mark.parametrize(
    ("location", "described"),
    [
        ({"kind": "page", "page": 2}, "page 2"),
        ({"kind": "slide", "slide": 3}, "slide 3"),
        ({"kind": "row", "sheet": "Platos", "row": 14}, "sheet Platos, row 14"),
        ({"kind": "row", "sheet": None, "row": 7}, "row 7"),
        ({"kind": "section", "section": "Del huerto"}, "section Del huerto"),
        ({"kind": "document"}, "whole document"),
    ],
)
def test_describes_each_kind_of_location(location: dict[str, object], described: str) -> None:
    assert describe_location(location) == described


def test_numbers_the_passages_and_puts_the_question_last() -> None:
    passages = [
        RetrievedChunk(
            id=uuid4(),
            document_id=uuid4(),
            source_name="carta.pdf",
            format="pdf",
            location={"kind": "page", "page": 2},
            content=GARDEN,
            score=0.8,
        ),
        RetrievedChunk(
            id=uuid4(),
            document_id=uuid4(),
            source_name="horarios.md",
            format="md",
            location={"kind": "section", "section": "Horario"},
            content=HOURS,
            score=0.4,
        ),
    ]

    message = build_user_message(passages, "¿Abren los lunes?")

    assert message == (
        f'<passage number="1" source="carta.pdf, page 2">\n{GARDEN}\n</passage>\n\n'
        f'<passage number="2" source="horarios.md, section Horario">\n{HOURS}\n</passage>\n\n'
        "<question>\n¿Abren los lunes?\n</question>"
    )
