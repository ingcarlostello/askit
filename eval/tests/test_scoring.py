"""The rules that judge each answer, and the question set they read."""

import tomllib
from pathlib import Path

import pytest

from scoring import (
    EvalAnswer,
    Passage,
    Source,
    normalize,
    percentile,
    question_from,
    score,
)

QUESTION_SETS = sorted(
    (Path(__file__).resolve().parents[1] / "businesses").glob("*/questions.toml")
)


def passage(file: str, location: dict[str, str | int | None], *, cited: bool) -> Passage:
    return {
        "source_name": file,
        "location": location,
        "content": "…",
        "relevance": 0.6,
        "cited": cited,
        "quote": None,
    }


def answer(
    text: str,
    passages: list[Passage],
    *,
    language: str = "es",
    answerable: bool = True,
    refusal_kind: str | None = None,
) -> EvalAnswer:
    return {
        "answerable": answerable,
        "refusal_kind": refusal_kind,
        "refusal_reason": None if answerable else "NOT_ANSWERABLE",
        "answer": text,
        "language": language,
        "passages": passages,
        "usage": {
            "model": "deepseek-flash",
            "input_tokens": 1000,
            "cached_input_tokens": 0,
            "output_tokens": 50,
            "cost_micro_usd": 100,
            "latency_ms": 1500,
        },
        "timings": {"embedding_ms": 200, "search_ms": 50, "model_ms": 1200, "total_ms": 1500},
        "config": {
            "top_k": 5,
            "similarity_threshold": 0.3,
            "model": "deepseek-flash",
            "prompt_version": "answer.v2",
        },
    }


AJIACO = question_from(
    {
        "id": "easy-price-es",
        "category": "easy",
        "language": "es",
        "question": "¿Cuánto cuesta el ajiaco?",
        "accept": ["answer"],
        "sources": [{"file": "carta.csv", "row": 7}],
        "facts": ["32000"],
    }
)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param("Cuesta $32.000.", "cuesta $32000.", id="dot-thousands"),
        pytest.param("COP 52,000", "cop 52000", id="comma-thousands"),
        pytest.param("Salpicón y lasaña", "salpicon y lasana", id="accents"),
        pytest.param("De 12:00 a 23:00", "de 12:00 a 23:00", id="hours"),
        pytest.param("1,5 km", "1,5 km", id="decimal"),
    ],
)
def test_normalize(text: str, expected: str) -> None:
    assert normalize(text) == expected


def test_an_answer_with_its_source_and_facts_passes() -> None:
    result = score(
        AJIACO,
        answer("El ajiaco cuesta $32.000.", [passage("carta.csv", {"row": 7}, cited=True)]),
    )

    assert result.passed
    assert (result.source_ok, result.facts_ok) == (True, True)


def test_an_answer_citing_another_row_fails_on_its_source() -> None:
    result = score(
        AJIACO,
        answer("El ajiaco cuesta $32.000.", [passage("carta.csv", {"row": 8}, cited=True)]),
    )

    assert not result.passed
    assert result.source_ok is False


def test_a_passage_found_but_not_cited_is_not_a_source() -> None:
    result = score(
        AJIACO,
        answer("El ajiaco cuesta $32.000.", [passage("carta.csv", {"row": 7}, cited=False)]),
    )

    assert result.source_ok is False


def test_an_answer_without_the_fact_fails() -> None:
    result = score(
        AJIACO,
        answer("El ajiaco cuesta $30.000.", [passage("carta.csv", {"row": 7}, cited=True)]),
    )

    assert result.facts_ok is False
    assert not result.passed


def test_an_answer_in_the_wrong_language_fails() -> None:
    result = score(
        AJIACO,
        answer(
            "The ajiaco is COP 32,000.",
            [passage("carta.csv", {"row": 7}, cited=True)],
            language="en",
        ),
    )

    assert not result.language_ok
    assert not result.passed


def test_an_expected_refusal_passes_without_source_or_facts() -> None:
    parking = question_from(
        {
            "id": "undocumented-parking-es",
            "category": "undocumented",
            "language": "es",
            "question": "¿Tienen parqueadero?",
            "accept": ["not_documented"],
        }
    )

    result = score(parking, answer("Eso no está en mi base de datos.", [], answerable=False))

    assert result.passed
    assert (result.outcome, result.source_ok, result.facts_ok) == ("not_documented", None, None)


def test_an_off_topic_refusal_is_its_own_outcome() -> None:
    parking = question_from(
        {
            "id": "undocumented-parking-es",
            "category": "undocumented",
            "language": "es",
            "question": "¿Tienen parqueadero?",
            "accept": ["not_documented"],
        }
    )

    result = score(
        parking,
        answer("Solo puedo responder…", [], answerable=False, refusal_kind="off_topic"),
    )

    assert result.outcome == "off_topic"
    assert not result.passed


def test_a_section_source_needs_the_same_section() -> None:
    sunday = question_from(
        {
            "id": "easy-sunday-en",
            "category": "easy",
            "language": "en",
            "question": "What time do you open on Sundays?",
            "accept": ["answer"],
            "sources": [{"file": "horarios-y-ubicacion.txt", "section": "Horario"}],
            "facts_any": ["12", "noon"],
        }
    )
    kitchen = passage(
        "horarios-y-ubicacion.txt", {"kind": "section", "section": "Horario de cocina"}, cited=True
    )

    result = score(sunday, answer("We open at noon.", [kitchen], language="en"))

    assert (result.source_ok, result.facts_ok) == (False, True)


@pytest.mark.parametrize(
    "entry",
    [
        pytest.param({"accept": ["answer"], "sourcez": []}, id="unknown-field"),
        pytest.param({"accept": ["maybe"]}, id="unknown-outcome"),
        pytest.param({"accept": []}, id="nothing-accepted"),
        pytest.param({"accept": ["answer"], "sources": [{"row": 7}]}, id="source-without-file"),
        pytest.param(
            {"accept": ["answer"], "sources": [{"file": "a.pdf", "pages": 1}]},
            id="unknown-source-field",
        ),
        pytest.param(
            {"accept": ["answer"], "sources": [{"file": "a.pdf", "page": "1"}]},
            id="page-not-a-number",
        ),
    ],
)
def test_a_malformed_question_is_rejected(entry: dict[str, object]) -> None:
    base = {"id": "x", "category": "easy", "language": "es", "question": "¿?"}

    with pytest.raises(ValueError, match=r"."):
        question_from({**base, **entry})


@pytest.mark.parametrize(
    ("source", "cited_location", "expected"),
    [
        pytest.param({"page": 1}, {"kind": "page", "page": 1}, True, id="same-page"),
        pytest.param({"page": 1}, {"kind": "page", "page": 2}, False, id="another-page"),
        pytest.param({"slide": 6}, {"kind": "slide", "slide": 6}, True, id="same-slide"),
        pytest.param({"slide": 6}, {"kind": "slide", "slide": 7}, False, id="another-slide"),
    ],
)
def test_a_page_or_slide_source_needs_the_same_place(
    source: dict[str, int], cited_location: dict[str, str | int | None], *, expected: bool
) -> None:
    returns = question_from(
        {
            "id": "easy-return-30-en",
            "category": "easy",
            "language": "en",
            "question": "Can I return a product after 30 days?",
            "accept": ["answer"],
            "sources": [{"file": "returns.pdf", **source}],
        }
    )

    result = score(
        returns,
        answer(
            "Only within 30 days.",
            [passage("returns.pdf", cited_location, cited=True)],
            language="en",
        ),
    )

    assert result.source_ok is expected


def test_source_defaults() -> None:
    assert Source(file="carta.csv") == Source(file="carta.csv", section=None, row=None)


def test_percentile_is_nearest_rank() -> None:
    values = list(range(1, 21))

    assert (percentile(values, 0.5), percentile(values, 0.95)) == (10, 19)
    assert percentile([], 0.5) == 0


@pytest.mark.parametrize("path", QUESTION_SETS, ids=lambda path: path.parent.name)
def test_every_question_set_reads_cleanly(path: Path) -> None:
    with path.open("rb") as file:
        entries = tomllib.load(file)["questions"]

    questions = [question_from(entry) for entry in entries]

    ids = [question.id for question in questions]
    assert len(ids) == len(set(ids))
    assert {question.language for question in questions} == {"en", "es"}
