"""What each similarity threshold would do to a run (plan, section 6), with no
new calls. From eval/:

    uv run python threshold.py results/<date>-low-threshold.json

Use a run made with a low threshold (run.py --threshold 0.1), where the model
saw almost every question: a threshold below the run's own can't be judged
from it, since those answers were never written."""

import argparse
import io
import json
import sys
from pathlib import Path

from report import Record, Run
from scoring import best_relevance

STEP = 0.02
HIGHEST = 0.60


def main() -> None:
    parser = argparse.ArgumentParser(description="Sweeps the similarity threshold over a run.")
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    run: Run = json.loads(args.run.read_text(encoding="utf-8"))
    print(render_sweep(run))


def render_sweep(run: Run) -> str:
    records = run["records"]
    lowest = run["config"]["similarity_threshold"]
    lines = [
        f"# Threshold sweep · {run['label']} (run at {lowest:.2f})",
        "",
        "Below the threshold, a question gets the off-topic refusal without the model (6b).",
        "",
        "| Threshold | Right answers lost | Off-topic refused without the model | "
        "Undocumented tagged off topic | Model calls saved |",
        "|---|---|---|---|---|",
    ]
    threshold = lowest
    while threshold <= HIGHEST + 1e-9:
        below = [record for record in records if best_relevance(record["answer"]) < threshold]
        lines.append(
            f"| {threshold:.2f} | {sum(_right_answer(r) for r in below)} | "
            f"{sum(_off_topic_expected(r) for r in below)} | "
            f"{sum(_undocumented_expected(r) for r in below)} | "
            f"{sum(r['answer']['usage']['model'] is not None for r in below)} |"
        )
        threshold = round(threshold + STEP, 2)
    right = [best_relevance(r["answer"]) for r in records if _right_answer(r)]
    refused = [best_relevance(r["answer"]) for r in records if "answer" not in r["accept"]]
    lines += [
        "",
        f"Right answers: best relevance from {min(right, default=0):.3f}.",
        f"Questions that must be refused: best relevance up to {max(refused, default=0):.3f}.",
    ]
    return "\n".join(lines)


def _right_answer(record: Record) -> bool:
    return record["score"]["passed"] and record["score"]["outcome"] == "answer"


def _off_topic_expected(record: Record) -> bool:
    return "answer" not in record["accept"] and "off_topic" in record["accept"]


def _undocumented_expected(record: Record) -> bool:
    return record["accept"] == ["not_documented"]


if __name__ == "__main__":
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
