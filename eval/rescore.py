"""Scores saved runs again with the current question set, without calling the
API (plan, Phase 7). When the set's rules change, the runs before and after
are then judged the same way. From eval/:

    uv run python rescore.py results/*.json

Rewrites each run's JSON scores and its Markdown summary, in place."""

import argparse
import io
import json
import sys
import tomllib
from pathlib import Path

from report import Run, render_summary, score_record
from scoring import question_from, score

HERE = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Scores saved runs with the current set.")
    parser.add_argument("runs", type=Path, nargs="+")
    args = parser.parse_args()
    for path in args.runs:
        run: Run = json.loads(path.read_text(encoding="utf-8"))
        changed = rescore(run)
        path.write_text(json.dumps(run, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        path.with_suffix(".md").write_text(render_summary(run), encoding="utf-8")
        passed = sum(record["score"]["passed"] for record in run["records"])
        print(f"{path.name}: {passed} of {len(run['records'])} passed, {changed} changed")


def rescore(run: Run) -> int:
    """Scores every record of `run` again, in place; returns how many changed."""
    with (HERE / run["question_set"]).open("rb") as file:
        questions = {
            question.id: question
            for question in (question_from(entry) for entry in tomllib.load(file)["questions"])
        }
    changed = 0
    for record in run["records"]:
        new_score = score_record(score(questions[record["id"]], record["answer"]))
        changed += new_score != record["score"]
        record["score"] = new_score
    return changed


if __name__ == "__main__":
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
