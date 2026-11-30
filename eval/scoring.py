"""How an answer is judged: by rules, with no model as judge (plan, Phase 7).
Pure functions over the question set and the API's answers."""

import math
import re
import unicodedata
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Literal, TypedDict, cast

type Outcome = Literal["answer", "not_documented", "off_topic"]

OUTCOMES: tuple[Outcome, ...] = ("answer", "not_documented", "off_topic")
# A dot or comma between a digit and exactly three more: "32.000", "52,000".
THOUSANDS = re.compile(r"(?<=\d)[.,](?=\d{3}(?!\d))")


class Passage(TypedDict):
    source_name: str
    location: dict[str, str | int | None]
    content: str
    relevance: float
    cited: bool
    quote: str | None


class Usage(TypedDict):
    model: str | None
    input_tokens: int
    cached_input_tokens: int
    output_tokens: int
    cost_micro_usd: int
    latency_ms: int


class Timings(TypedDict):
    embedding_ms: int
    search_ms: int
    model_ms: int
    total_ms: int


class Config(TypedDict):
    top_k: int
    similarity_threshold: float
    model: str
    prompt_version: str


class EvalAnswer(TypedDict):
    """What POST /eval/ask returns: the API's EvalAnswerOut."""

    answerable: bool
    refusal_kind: str | None
    refusal_reason: str | None
    answer: str
    language: str
    passages: list[Passage]
    usage: Usage
    timings: Timings
    config: Config


@dataclass(frozen=True)
class Source:
    file: str
    section: str | None = None
    row: int | None = None
    # A PDF's page or a presentation's slide, as the API's citation names them.
    page: int | None = None
    slide: int | None = None


@dataclass(frozen=True)
class Question:
    id: str
    category: str
    language: str
    question: str
    accept: tuple[Outcome, ...]
    suggested: bool = False
    previous: str | None = None
    sources: tuple[Source, ...] = ()
    facts: tuple[str, ...] = ()
    facts_any: tuple[str, ...] = ()


@dataclass(frozen=True)
class Score:
    outcome: Outcome
    outcome_ok: bool
    language_ok: bool
    # None when not checked: the result isn't an answer, or the question names
    # no source (or no facts).
    source_ok: bool | None
    facts_ok: bool | None

    @property
    def passed(self) -> bool:
        return (
            self.outcome_ok
            and self.language_ok
            and self.source_ok is not False
            and self.facts_ok is not False
        )


def normalize(text: str) -> str:
    """Lowercase, without accents or thousands separators: "$32.000" is "$32000"."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    without_accents = "".join(char for char in decomposed if not unicodedata.combining(char))
    return THOUSANDS.sub("", without_accents)


def question_from(raw: Mapping[str, object]) -> Question:
    """One entry of a questions.toml, checked: a typo must fail, not score."""
    allowed = {field for field in Question.__dataclass_fields__}
    unknown = set(raw) - allowed
    if unknown:
        raise ValueError(f"unknown fields {sorted(unknown)} in {raw.get('id')}")
    accept = tuple(_strings(raw, "accept"))
    if not accept or any(outcome not in OUTCOMES for outcome in accept):
        raise ValueError(f"accept must list some of {OUTCOMES} in {raw.get('id')}")
    return Question(
        id=_string(raw, "id"),
        category=_string(raw, "category"),
        language=_string(raw, "language"),
        question=_string(raw, "question"),
        accept=cast(tuple[Outcome, ...], accept),
        suggested=bool(raw.get("suggested", False)),
        previous=str(raw["previous"]) if "previous" in raw else None,
        sources=tuple(_source(item) for item in _list(raw, "sources")),
        facts=tuple(_strings(raw, "facts")),
        facts_any=tuple(_strings(raw, "facts_any")),
    )


def outcome_of(answer: EvalAnswer) -> Outcome:
    if answer["answerable"]:
        return "answer"
    return "off_topic" if answer["refusal_kind"] == "off_topic" else "not_documented"


def cites_expected_source(sources: Sequence[Source], passages: Sequence[Passage]) -> bool:
    return any(
        _matches(source, passage) for passage in passages if passage["cited"] for source in sources
    )


def has_facts(question: Question, answer_text: str) -> bool:
    text = normalize(answer_text)
    has_all = all(normalize(fact) in text for fact in question.facts)
    has_any = not question.facts_any or any(normalize(fact) in text for fact in question.facts_any)
    return has_all and has_any


def score(question: Question, answer: EvalAnswer) -> Score:
    outcome = outcome_of(answer)
    is_answer = outcome == "answer"
    checks_facts = is_answer and bool(question.facts or question.facts_any)
    return Score(
        outcome=outcome,
        outcome_ok=outcome in question.accept,
        language_ok=answer["language"] == question.language,
        source_ok=cites_expected_source(question.sources, answer["passages"])
        if is_answer and question.sources
        else None,
        facts_ok=has_facts(question, answer["answer"]) if checks_facts else None,
    )


def best_relevance(answer: EvalAnswer) -> float:
    """The closest passage found, 0 when the search found none."""
    return max((passage["relevance"] for passage in answer["passages"]), default=0.0)


def percentile(values: Sequence[int], share: float) -> int:
    """Nearest-rank percentile: `share` 0.5 is the median, 0.95 the p95."""
    if not values:
        return 0
    ordered = sorted(values)
    # The epsilon keeps 0.95 * 20 at rank 19, whatever the float rounding.
    rank = max(1, math.ceil(share * len(ordered) - 1e-9))
    return ordered[min(rank, len(ordered)) - 1]


def _matches(source: Source, passage: Passage) -> bool:
    """The same file and, for each place the source names, the same place."""
    location = passage["location"]
    places = {
        "section": source.section,
        "row": source.row,
        "page": source.page,
        "slide": source.slide,
    }
    return passage["source_name"] == source.file and all(
        expected is None or location.get(key) == expected for key, expected in places.items()
    )


def _string(raw: Mapping[str, object], key: str) -> str:
    value = raw.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError(f"{key} must be a text in {raw.get('id')}")
    return value


def _list(raw: Mapping[str, object], key: str) -> list[object]:
    value = raw.get(key, [])
    if not isinstance(value, list):
        raise ValueError(f"{key} must be a list in {raw.get('id')}")
    return value


def _strings(raw: Mapping[str, object], key: str) -> list[str]:
    values = _list(raw, key)
    if not all(isinstance(value, str) for value in values):
        raise ValueError(f"{key} must list texts in {raw.get('id')}")
    return [str(value) for value in values]


def _source(item: object) -> Source:
    if not isinstance(item, dict) or not isinstance(item.get("file"), str):
        raise ValueError(f"a source needs a file: {item}")
    unknown = set(item) - set(Source.__dataclass_fields__)
    if unknown:
        raise ValueError(f"unknown source fields {sorted(unknown)}: {item}")
    section = item.get("section")
    if section is not None and not isinstance(section, str):
        raise ValueError(f"a source's section must be a text: {item}")
    row, page, slide = (_place_number(item, key) for key in ("row", "page", "slide"))
    return Source(file=item["file"], section=section, row=row, page=page, slide=slide)


def _place_number(item: Mapping[str, object], key: str) -> int | None:
    value = item.get(key)
    if value is not None and not isinstance(value, int):
        raise ValueError(f"a source's {key} must be a number: {item}")
    return value
