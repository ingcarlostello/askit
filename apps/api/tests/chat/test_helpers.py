from uuid import uuid4

import pytest

from askit_api.chat.constants import REFUSALS, ContactKind
from askit_api.chat.helpers import (
    CheckedAnswer,
    ContactChannel,
    RefusalReason,
    ReplyVoice,
    build_user_message,
    check_answer,
    describe_location,
    detect_language,
    find_quote,
    passages_reaching,
    refusal_text,
)
from askit_api.chat.schemas import ModelAnswer, ModelCitation
from askit_api.core.i18n import Locale
from askit_api.retrieval.repository import RetrievedChunk

GARDEN = "Del huerto. Platos sin carne: risotto de hongos y lasaña de berenjena."
HOURS = "Horario. De martes a domingo, de 12:00 a 23:00 (cocina hasta 22:30)."


def answer(
    *citations: tuple[int, str],
    answerable: bool = True,
    text: str = "Sí.",
    off_topic: bool = False,
) -> ModelAnswer:
    return ModelAnswer(
        language="es",
        answerable=answerable,
        off_topic=off_topic,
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
        (answer(answerable=False, off_topic=True), "OFF_TOPIC"),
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


def test_an_answer_with_its_citations_counts_even_if_also_marked_off_topic() -> None:
    checked = check_answer(answer((1, "risotto de hongos"), off_topic=True), [GARDEN])

    assert checked == CheckedAnswer(answer="Sí.", quotes={0: "risotto de hongos"})


def passage_scored(score: float) -> RetrievedChunk:
    return RetrievedChunk(
        id=uuid4(),
        document_id=uuid4(),
        source_name="carta.pdf",
        format="pdf",
        location={"kind": "page", "page": 2},
        content=GARDEN,
        score=score,
    )


def test_keeps_the_passages_that_reach_the_threshold_including_one_exactly_on_it() -> None:
    found = [passage_scored(0.7), passage_scored(0.3), passage_scored(0.29)]

    assert passages_reaching(found, 0.3) == found[:2]


def test_no_passage_reaches_the_threshold() -> None:
    assert passages_reaching([passage_scored(0.29), passage_scored(0.1)], 0.3) == []


@pytest.mark.parametrize(
    ("question", "language"),
    [
        pytest.param("¿En qué año se extinguieron los dinosaurios?", "es", id="es-opening-mark"),
        pytest.param("tienen wifi", "es", id="es-common-word"),
        pytest.param("Escribe un poema sobre el mar", "es", id="es-no-marks"),
        pytest.param("hola", "es", id="es-greeting"),
        pytest.param("What year did the dinosaurs go extinct?", "en", id="en"),
        pytest.param("How do I fix a flat tire?", "en", id="en-how"),
        pytest.param("Is the café open?", "en", id="en-with-an-accent"),
    ],
)
@pytest.mark.parametrize("fallback", ["en", "es"])
def test_detects_the_language_of_a_question(
    question: str, language: Locale, fallback: Locale
) -> None:
    assert detect_language(question, fallback) == language


@pytest.mark.parametrize("fallback", ["en", "es"])
@pytest.mark.parametrize("question", ["wifi?", "Explain quantum physics", "12345"])
def test_an_inconclusive_question_uses_the_fallback(question: str, fallback: Locale) -> None:
    assert detect_language(question, fallback) == fallback


UNNAMED = ReplyVoice()
TERRAZA = ReplyVoice(
    business_name="La Terraza", contact=ContactChannel(kind="whatsapp", value="+57 300 000 0000")
)


@pytest.mark.parametrize("locale", ["en", "es"])
def test_the_refusal_is_in_the_given_language_and_stable(locale: Locale) -> None:
    text = refusal_text(locale, "¿Tienen parqueadero?", "NOT_ANSWERABLE", voice=UNNAMED)

    assert text in REFUSALS[locale]
    assert refusal_text(locale, "¿Tienen parqueadero?", "NOT_ANSWERABLE", voice=UNNAMED) == text


@pytest.mark.parametrize(
    ("locale", "expected"),
    [
        ("en", "I can only answer with this business's information, and that isn't in it."),
        (
            "es",
            "Solo puedo responder con la información de este negocio, y eso no aparece en ella.",
        ),
    ],
)
@pytest.mark.parametrize("reason", ["OFF_TOPIC", "BELOW_THRESHOLD"])
def test_an_off_topic_question_gets_its_own_refusal(
    locale: Locale, expected: str, reason: RefusalReason
) -> None:
    assert refusal_text(locale, "¿Y los dinosaurios?", reason, voice=UNNAMED) == expected


@pytest.mark.parametrize(
    "reason",
    ["NO_PASSAGES", "INVALID_OUTPUT", "NOT_ANSWERABLE", "NO_CITATION", "INVENTED_CITATION"],
)
def test_every_other_reason_gets_the_refusal_for_what_isnt_documented(
    reason: RefusalReason,
) -> None:
    assert refusal_text("es", "¿Tienen parqueadero?", reason, voice=UNNAMED) in REFUSALS["es"]


@pytest.mark.parametrize(
    ("locale", "expected"),
    [
        ("en", "I can only answer with La Terraza's information, and that isn't in it."),
        ("es", "Solo puedo responder con la información de La Terraza, y eso no aparece en ella."),
    ],
)
def test_the_off_topic_refusal_names_the_business_and_never_its_channel(
    locale: Locale, expected: str
) -> None:
    assert refusal_text(locale, "¿Y los dinosaurios?", "OFF_TOPIC", voice=TERRAZA) == expected


@pytest.mark.parametrize(
    ("kind", "value", "locale", "sentence"),
    [
        (
            "whatsapp",
            "+57 300 000 0000",
            "es",
            "Te recomiendo contactar a La Terraza por WhatsApp al +57 300 000 0000.",
        ),
        (
            "whatsapp",
            "+57 300 000 0000",
            "en",
            "I recommend contacting La Terraza on WhatsApp at +57 300 000 0000.",
        ),
        (
            "phone",
            "+57 607 000 0000",
            "es",
            "Te recomiendo llamar a La Terraza al +57 607 000 0000.",
        ),
        ("phone", "+57 607 000 0000", "en", "I recommend calling La Terraza at +57 607 000 0000."),
        (
            "email",
            "hola@laterraza.example",
            "es",
            "Te recomiendo escribirle a La Terraza al correo hola@laterraza.example.",
        ),
        (
            "email",
            "hola@laterraza.example",
            "en",
            "I recommend writing to La Terraza at hola@laterraza.example.",
        ),
        (
            "url",
            "https://laterraza.example/contacto",
            "es",
            "Te recomiendo contactar a La Terraza en https://laterraza.example/contacto.",
        ),
        (
            "url",
            "https://laterraza.example/contacto",
            "en",
            "I recommend contacting La Terraza at https://laterraza.example/contacto.",
        ),
    ],
)
def test_a_refusal_for_what_isnt_documented_ends_with_the_channel(
    kind: ContactKind, value: str, locale: Locale, sentence: str
) -> None:
    voice = ReplyVoice(business_name="La Terraza", contact=ContactChannel(kind=kind, value=value))

    text = refusal_text(locale, "¿Tienen parqueadero?", "NOT_ANSWERABLE", voice=voice)

    assert text.endswith(f" {sentence}")
    assert text.removesuffix(f" {sentence}") in REFUSALS[locale]


def test_the_channel_without_a_name_speaks_of_this_business() -> None:
    voice = ReplyVoice(contact=ContactChannel(kind="phone", value="+57 607 000 0000"))

    text = refusal_text("es", "¿Tienen parqueadero?", "NO_PASSAGES", voice=voice)

    assert text.endswith(" Te recomiendo llamar a este negocio al +57 607 000 0000.")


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
