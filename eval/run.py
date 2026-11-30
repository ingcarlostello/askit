"""Runs a question set against the evaluation endpoint and writes the results
(plan, Phases 7 and 9). From eval/, with the API running locally:

    uv run --env-file .env python run.py --label baseline
    uv run --env-file .env python run.py --label top-k-3 --top-k 3
    uv run --env-file .env python run.py --label bolt-and-byte-baseline \\
        --set businesses/bolt-and-byte/questions.toml

A set asks the business of its folder, whose id comes from .env
(EVAL_BUSINESS_ID_BOLT_AND_BYTE for businesses/bolt-and-byte/). Each run writes
results/<date>-<label>.json (every answer, as the API gave it) and
results/<date>-<label>.md (the summary)."""

import argparse
import io
import json
import os
import re
import sys
import time
import tomllib
from datetime import UTC, datetime
from pathlib import Path

import httpx

from report import Record, Run, render_summary, score_record
from scoring import EvalAnswer, Question, question_from, score

HERE = Path(__file__).resolve().parent
DEFAULT_SET = HERE / "businesses" / "la-terraza" / "questions.toml"
RESULTS = HERE / "results"
LABEL = re.compile(r"^[a-z0-9][a-z0-9-]*$")
# A question answered by the model can take a few seconds; DeepSeek's own
# timeout is 30 s, with retries.
TIMEOUT = httpx.Timeout(120.0, connect=5.0)


def main() -> None:
    args = parse_args()
    questions = load_questions(args.set, args.only)
    overrides: dict[str, str | int | float] = {
        key: value
        for key, value in (
            ("top_k", args.top_k),
            ("similarity_threshold", args.threshold),
            ("model", args.model),
        )
        if value is not None
    }
    business_id = required_env(business_variable(args.set))
    headers = {"X-Internal-Secret": required_env("INTERNAL_API_SECRET")}
    base_url = os.environ.get("ASKIT_API_URL", "http://127.0.0.1:8000")

    records: list[Record] = []
    with httpx.Client(base_url=base_url, headers=headers, timeout=TIMEOUT) as client:
        for number, question in enumerate(questions, start=1):
            record = ask(client, business_id, question, overrides)
            records.append(record)
            mark = "pass" if record["score"]["passed"] else "FAIL"
            print(
                f"{number:>3}/{len(questions)} {mark} {question.id} → {record['score']['outcome']}"
            )

    run: Run = {
        "label": args.label,
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "question_set": args.set.relative_to(HERE).as_posix(),
        "overrides": overrides,
        "config": records[0]["answer"]["config"],
        "records": records,
    }
    write(run)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Runs a question set against /eval/ask.")
    parser.add_argument("--label", required=True, help="names the results: lowercase and dashes")
    parser.add_argument("--set", type=Path, default=DEFAULT_SET, help="a questions.toml")
    parser.add_argument("--top-k", type=int, help="passages the search returns (1 to 20)")
    parser.add_argument("--threshold", type=float, help="similarity threshold, above 0, below 1")
    parser.add_argument("--model", choices=["deepseek-flash", "deepseek-v4-pro"])
    parser.add_argument("--only", help="comma-separated question ids, to try a few")
    args = parser.parse_args()
    if not LABEL.match(args.label):
        parser.error("--label: lowercase letters, digits and dashes")
    args.set = args.set.resolve()
    return args


def load_questions(path: Path, only: str | None) -> list[Question]:
    with path.open("rb") as file:
        raw = tomllib.load(file)
    questions = [question_from(entry) for entry in raw["questions"]]
    ids = [question.id for question in questions]
    if len(set(ids)) != len(ids):
        sys.exit("Two questions share an id.")
    if only:
        wanted = {item.strip() for item in only.split(",")}
        if unknown := wanted - set(ids):
            sys.exit(f"Unknown question ids: {', '.join(sorted(unknown))}")
        questions = [question for question in questions if question.id in wanted]
    return questions


def ask(
    client: httpx.Client,
    business_id: str,
    question: Question,
    overrides: dict[str, str | int | float],
) -> Record:
    payload = {
        "business_id": business_id,
        "question": question.question,
        "locale": question.language,
        **overrides,
    }
    started = time.perf_counter()
    response = client.post("/eval/ask", json=payload)
    wall_ms = round((time.perf_counter() - started) * 1000)
    if response.status_code != 200:
        sys.exit(f"{question.id}: the API answered {response.status_code}: {response.text}")
    answer: EvalAnswer = response.json()
    return {
        "id": question.id,
        "category": question.category,
        "language": question.language,
        "suggested": question.suggested,
        "question": question.question,
        "previous": question.previous,
        "accept": list(question.accept),
        "answer": answer,
        "wall_ms": wall_ms,
        "score": score_record(score(question, answer)),
    }


def write(run: Run) -> None:
    RESULTS.mkdir(exist_ok=True)
    stem = RESULTS / f"{run['created_at'][:10]}-{run['label']}"
    json_path, summary_path = stem.with_suffix(".json"), stem.with_suffix(".md")
    json_path.write_text(json.dumps(run, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary_path.write_text(render_summary(run), encoding="utf-8")
    passed = sum(record["score"]["passed"] for record in run["records"])
    print(f"\n{passed} of {len(run['records'])} passed.")
    print(f"Wrote results/{json_path.name} and results/{summary_path.name}.")


def business_variable(question_set: Path) -> str:
    """The .env variable with the id of the business a set asks, from the
    set's folder: businesses/bolt-and-byte/ → EVAL_BUSINESS_ID_BOLT_AND_BYTE."""
    return "EVAL_BUSINESS_ID_" + question_set.parent.name.upper().replace("-", "_")


def required_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        sys.exit(f"{name} is missing: copy .env.example to .env and fill it in.")
    return value


if __name__ == "__main__":
    # The console may not be UTF-8 (Windows); the files always are.
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
