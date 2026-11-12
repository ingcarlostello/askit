"""Compares two runs of the same question set (plan, Phase 7). From eval/:

    uv run python compare.py results/<date>-baseline.json results/<date>-top-k-3.json

Prints the comparison in Markdown; --out also writes it to a file."""

import argparse
import io
import json
import sys
from pathlib import Path

from report import (
    CATEGORIES,
    CHECK,
    Record,
    Run,
    describe_config,
    in_category,
    micro_usd_total,
    passed_count,
)
from scoring import percentile


def main() -> None:
    parser = argparse.ArgumentParser(description="Compares two evaluation runs.")
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--out", type=Path, help="also write the comparison here")
    args = parser.parse_args()
    text = render_comparison(load(args.before), load(args.after))
    print(text)
    if args.out:
        args.out.write_text(text, encoding="utf-8")


def load(path: Path) -> Run:
    run: Run = json.loads(path.read_text(encoding="utf-8"))
    return run


def render_comparison(before: Run, after: Run) -> str:
    a, b = before["records"], after["records"]
    lines = [
        f"# {before['label']} → {after['label']}",
        "",
        f"- **{before['label']}**: {describe_config(before)}",
        f"- **{after['label']}**: {describe_config(after)}",
        "",
        f"| | {before['label']} | {after['label']} |",
        "|---|---|---|",
        f"| Passed | {passed_count(a)} | {passed_count(b)} |",
        f"| Suggested questions | {passed_count(a, _suggested)} | {passed_count(b, _suggested)} |",
    ]
    for category in CATEGORIES:
        if any(record["category"] == category for record in [*a, *b]):
            keep = in_category(category)
            lines.append(f"| {category} | {passed_count(a, keep)} | {passed_count(b, keep)} |")
    lines += [
        f"| Wait p50 / p95 (ms) | {_wait(a)} | {_wait(b)} |",
        f"| API total p50 / p95 (ms) | {_total(a)} | {_total(b)} |",
        f"| Input tokens per answer | {_mean_input(a)} | {_mean_input(b)} |",
        f"| Cost of the run (micro-USD) | {micro_usd_total(a)} | {micro_usd_total(b)} |",
        "",
        *_changes(a, b, before["label"], after["label"]),
    ]
    return "\n".join(lines)


def _changes(a: list[Record], b: list[Record], label_a: str, label_b: str) -> list[str]:
    after_by_id = {record["id"]: record for record in b}
    changed = [
        (record, after_by_id[record["id"]])
        for record in a
        if record["id"] in after_by_id and _differs(record, after_by_id[record["id"]])
    ]
    lines = ["## Questions that changed", ""]
    if not changed:
        return [*lines, "None.", ""]
    lines += [f"| Question | {label_a} | {label_b} |", "|---|---|---|"]
    lines += [f"| `{old['id']}` | {_cell(old)} | {_cell(new)} |" for old, new in changed]
    only = sorted({record["id"] for record in a} ^ set(after_by_id))
    if only:
        lines += ["", f"In one run only: {', '.join(only)}."]
    return [*lines, ""]


def _differs(old: Record, new: Record) -> bool:
    return (
        old["score"]["passed"] != new["score"]["passed"]
        or old["score"]["outcome"] != new["score"]["outcome"]
    )


def _cell(record: Record) -> str:
    return f"{CHECK[record['score']['passed']]} {record['score']['outcome']}"


def _suggested(record: Record) -> bool:
    return record["suggested"]


def _wait(records: list[Record]) -> str:
    values = [record["wall_ms"] for record in records]
    return f"{percentile(values, 0.5)} / {percentile(values, 0.95)}"


def _total(records: list[Record]) -> str:
    values = [record["answer"]["timings"]["total_ms"] for record in records]
    return f"{percentile(values, 0.5)} / {percentile(values, 0.95)}"


def _mean_input(records: list[Record]) -> int:
    called = [r for r in records if r["answer"]["usage"]["model"] is not None]
    if not called:
        return 0
    return round(sum(r["answer"]["usage"]["input_tokens"] for r in called) / len(called))


if __name__ == "__main__":
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
