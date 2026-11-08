from askit_api.suggestions.helpers import (
    SamplePassage,
    accept_suggestions,
    build_user_message,
    fit_passages,
)
from askit_api.suggestions.schemas import ModelSuggestion, ModelSuggestions, SuggestedQuestion

SUNDAYS = SuggestedQuestion(en="Do you open on Sundays?", es="¿Abren los domingos?")


def passage(content: str, source_name: str = "carta.md") -> SamplePassage:
    return SamplePassage(source_name=source_name, content=content)


def suggestions(*questions: tuple[int, str, str]) -> ModelSuggestions:
    return ModelSuggestions(
        questions=[ModelSuggestion(passage=number, en=en, es=es) for number, en, es in questions]
    )


def test_fit_passages_keeps_them_in_order_while_they_fit() -> None:
    passages = [passage("a" * 40), passage("b" * 40), passage("c" * 40)]

    assert fit_passages(passages, 100) == passages[:2]


def test_fit_passages_stops_at_the_first_that_doesnt_fit() -> None:
    passages = [passage("a" * 60), passage("b" * 60), passage("c" * 10)]

    assert fit_passages(passages, 100) == passages[:1]


def test_fit_passages_always_keeps_the_first() -> None:
    long = passage("a" * 500)

    assert fit_passages([long, passage("b")], 100) == [long]


def test_the_model_reads_each_passage_numbered_with_its_source() -> None:
    message = build_user_message(
        [passage("Abrimos a las 12.", "horario.md"), passage("Sin mascotas.", "reglas.pdf")]
    )

    assert message == (
        '<passage number="1" source="horario.md">\nAbrimos a las 12.\n</passage>\n\n'
        '<passage number="2" source="reglas.pdf">\nSin mascotas.\n</passage>'
    )


def test_accepts_only_questions_answered_by_a_passage_it_was_given() -> None:
    output = suggestions(
        (0, "Is there parking?", "¿Hay parqueadero?"),
        (1, SUNDAYS.en, SUNDAYS.es),
        (3, "Can I book?", "¿Puedo reservar?"),
    )

    assert accept_suggestions(output, passage_count=2) == [SUNDAYS]


def test_drops_a_question_missing_a_language_or_too_long_for_a_pill() -> None:
    too_long = "Do you " + "really " * 12 + "open on Sundays?"
    output = suggestions(
        (1, " ", "¿Abren?"),
        (1, "Open?", ""),
        (1, too_long, "¿Abren los domingos?"),
        (1, f"  {SUNDAYS.en} ", f" {SUNDAYS.es}\n"),
    )

    assert accept_suggestions(output, passage_count=1) == [SUNDAYS]


def test_drops_a_repeat_in_either_language() -> None:
    output = suggestions(
        (1, SUNDAYS.en, SUNDAYS.es),
        (1, SUNDAYS.en.upper(), "¿Están abiertos los domingos?"),
        (1, "Are you open on Sundays?", SUNDAYS.es.lower()),
    )

    assert accept_suggestions(output, passage_count=1) == [SUNDAYS]


def test_keeps_at_most_four() -> None:
    output = suggestions(*[(1, f"Question {n}?", f"¿Pregunta {n}?") for n in range(6)])

    accepted = accept_suggestions(output, passage_count=1)

    assert [question.en for question in accepted] == [f"Question {n}?" for n in range(4)]


def test_a_stored_question_reads_in_either_language() -> None:
    assert (SUNDAYS.text("en"), SUNDAYS.text("es")) == (SUNDAYS.en, SUNDAYS.es)
