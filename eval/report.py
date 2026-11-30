"""A run's results file and its summary in Markdown (plan, Phase 7)."""

from collections.abc import Callable, Sequence
from typing import Final, TypedDict

from scoring import Config, EvalAnswer, Passage, Score, best_relevance, percentile

CATEGORIES: Final = (
    "easy",
    "ambiguous",
    "undocumented",
    "off_topic",
    "cross_business",
    "follow_up",
)
CHECK: Final = {True: "✓", False: "✗", None: "·"}


class ScoreRecord(TypedDict):
    outcome: str
    outcome_ok: bool
    language_ok: bool
    source_ok: bool | None
    facts_ok: bool | None
    passed: bool


class Record(TypedDict):
    id: str
    category: str
    language: str
    suggested: bool
    question: str
    previous: str | None
    accept: list[str]
    answer: EvalAnswer
    # What the script waited for the answer, request and connection included.
    wall_ms: int
    score: ScoreRecord


class Run(TypedDict):
    label: str
    created_at: str
    question_set: str
    # What the run asked the API to change; empty for its own settings.
    overrides: dict[str, str | int | float]
    config: Config
    records: list[Record]


def score_record(result: Score) -> ScoreRecord:
    """A score as the results file keeps it."""
    return {
        "outcome": result.outcome,
        "outcome_ok": result.outcome_ok,
        "language_ok": result.language_ok,
        "source_ok": result.source_ok,
        "facts_ok": result.facts_ok,
        "passed": result.passed,
    }


def render_summary(run: Run) -> str:
    records = run["records"]
    return "\n".join(
        [
            f"# Evaluation · {run['label']}",
            "",
            describe_config(run),
            "",
            *_result_section(records),
            *_time_section(records),
            *_cost_section(records),
            *_relevance_section(records),
            *_questions_section(records),
            *_failures_section(records),
        ]
    )


def describe_config(run: Run) -> str:
    config = run["config"]
    return (
        f"{run['created_at'][:10]} · top-k {config['top_k']} · threshold "
        f"{config['similarity_threshold']:.2f} · {config['model']} · {config['prompt_version']} · "
        f"{len(run['records'])} questions"
    )


def passed_count(records: Sequence[Record], keep: Callable[[Record], bool] | None = None) -> str:
    chosen = [record for record in records if keep is None or keep(record)]
    passed = sum(record["score"]["passed"] for record in chosen)
    return f"{passed} / {len(chosen)}"


def micro_usd_total(records: Sequence[Record]) -> int:
    return sum(record["answer"]["usage"]["cost_micro_usd"] for record in records)


def _result_section(records: Sequence[Record]) -> list[str]:
    passed = sum(record["score"]["passed"] for record in records)
    share = round(100 * passed / len(records)) if records else 0
    lines = [
        "## Result",
        "",
        f"**{passed} of {len(records)} passed ({share} %).** "
        f"Suggested questions: {passed_count(records, lambda record: record['suggested'])}.",
        "",
        "| Category | Passed |",
        "|---|---|",
    ]
    lines += [
        f"| {category} | {passed_count(records, in_category(category))} |"
        for category in CATEGORIES
        if any(record["category"] == category for record in records)
    ]
    lines += ["", "| Language | Passed |", "|---|---|"]
    lines += [
        f"| {language} | {passed_count(records, in_language(language))} |"
        for language in sorted({record["language"] for record in records})
    ]
    return [*lines, ""]


def in_category(category: str) -> Callable[[Record], bool]:
    return lambda record: record["category"] == category


def in_language(language: str) -> Callable[[Record], bool]:
    return lambda record: record["language"] == language


def _time_section(records: Sequence[Record]) -> list[str]:
    timings = [record["answer"]["timings"] for record in records]
    steps: list[tuple[str, list[int]]] = [
        ("Wait seen by the script", [record["wall_ms"] for record in records]),
        ("Answer in the API (total)", [timing["total_ms"] for timing in timings]),
        ("Question's embedding", [timing["embedding_ms"] for timing in timings]),
        ("Search", [timing["search_ms"] for timing in timings]),
        ("Model (questions that called it)", _model_times(records)),
    ]
    lines = ["## Time, in ms", "", "| Step | p50 | p95 | Max |", "|---|---|---|---|"]
    lines += [
        f"| {name} | {percentile(values, 0.5)} | {percentile(values, 0.95)} | "
        f"{max(values, default=0)} |"
        for name, values in steps
    ]
    note = (
        "The script's wait includes what the API's total leaves out: the request, the"
        " business lookup and the database connection."
    )
    return [*lines, "", note, ""]


def _cost_section(records: Sequence[Record]) -> list[str]:
    called = [record for record in records if record["answer"]["usage"]["model"] is not None]
    total = micro_usd_total(records)
    if not called:
        return ["## Tokens and cost", "", "No question called the model.", ""]
    mean_input = round(sum(r["answer"]["usage"]["input_tokens"] for r in called) / len(called))
    mean_cached = round(
        sum(r["answer"]["usage"]["cached_input_tokens"] for r in called) / len(called)
    )
    mean_output = round(sum(r["answer"]["usage"]["output_tokens"] for r in called) / len(called))
    return [
        "## Tokens and cost",
        "",
        f"{len(called)} of {len(records)} questions called the model; the rest were refused"
        " without it.",
        f"Per question that called it: {mean_input} input tokens ({mean_cached} of them cached)"
        f" and {mean_output} output tokens, {round(total / len(called))} micro-USD.",
        f"All the run: {total} micro-USD (USD {total / 1_000_000:.4f}), at the price of the"
        " moment: off-peak is half (plan, 10.3).",
        "",
    ]


def _relevance_section(records: Sequence[Record]) -> list[str]:
    lines = [
        "## Best relevance found, by category",
        "",
        "What the similarity threshold is set from (plan, section 6).",
        "",
        "| Category | Min | Max |",
        "|---|---|---|",
    ]
    for category in CATEGORIES:
        values = [best_relevance(r["answer"]) for r in records if r["category"] == category]
        if values:
            lines.append(f"| {category} | {min(values):.3f} | {max(values):.3f} |")
    return [*lines, ""]


def _questions_section(records: Sequence[Record]) -> list[str]:
    lines = [
        "## Questions",
        "",
        "| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for record in records:
        score, answer = record["score"], record["answer"]
        lines.append(
            f"| {CHECK[score['passed']]} `{record['id']}` | {' or '.join(record['accept'])} | "
            f"{score['outcome']} | {CHECK[score['language_ok']]} | {CHECK[score['source_ok']]} | "
            f"{CHECK[score['facts_ok']]} | {best_relevance(answer):.3f} | "
            f"{answer['timings']['total_ms']} | {answer['usage']['cost_micro_usd']} |"
        )
    return [*lines, ""]


def _failures_section(records: Sequence[Record]) -> list[str]:
    failed = [record for record in records if not record["score"]["passed"]]
    lines = ["## What failed", ""]
    if not failed:
        return [*lines, "Nothing.", ""]
    for record in failed:
        answer = record["answer"]
        cited = [_where(passage) for passage in answer["passages"] if passage["cited"]]
        lines += [
            f"- `{record['id']}`: «{record['question']}»",
            f"  - Got {record['score']['outcome']}"
            + (f" ({answer['refusal_reason']})" if answer["refusal_reason"] else "")
            + f", in {answer['language']}: «{answer['answer']}»",
            f"  - Cited: {', '.join(cited) if cited else 'nothing'}",
        ]
        if record["previous"]:
            lines.append(f"  - After: «{record['previous']}»")
    return [*lines, ""]


def _model_times(records: Sequence[Record]) -> list[int]:
    return [
        record["answer"]["timings"]["model_ms"]
        for record in records
        if record["answer"]["usage"]["model"] is not None
    ]


def _where(passage: Passage) -> str:
    location = passage["location"]
    number = location.get("page") or location.get("slide")
    kind = location.get("kind")
    place = (
        location.get("section") or location.get("row") or (f"{kind} {number}" if number else kind)
    )
    return f"{passage['source_name']} ({place})"
