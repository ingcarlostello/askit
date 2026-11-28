"""Measures the cut that groups uncovered questions (plan, 8.5a1), precision
first. From eval/, with the API running locally:

    uv run --env-file .env python grouping.py

It sends the set's questions to /eval/similarities, which compares them with
the vectors the chat's search gives them, and writes
results/<date>-grouping.json (the questions and every pair's similarity) and
results/<date>-grouping.md (the sweep).

A question joins a group when its similarity to the group's first question is
at or above the cut (plan, 8.5a2). The cut to use is the lowest one that no
pair of questions from different groups reaches: whatever order they come in,
none lands in a group that asks for something else."""

import argparse
import io
import json
import math
import os
import sys
import tomllib
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TypedDict

import httpx

from run import required_env

HERE = Path(__file__).resolve().parent
DEFAULT_SET = HERE / "businesses" / "la-terraza" / "uncovered.toml"
RESULTS = HERE / "results"
TIMEOUT = httpx.Timeout(120.0, connect=5.0)
# The cuts the sweep tries, in hundredths.
LOWEST = 50
HIGHEST = 95
# Pairs listed at each end of the report.
LISTED_PAIRS = 8

type Matrix = list[list[float]]


@dataclass(frozen=True)
class Question:
    group: str
    text: str


@dataclass(frozen=True)
class CutRow:
    cut: float
    # Pairs of questions from different groups at or above the cut: each one
    # could put a question in a group that asks for something else.
    wrong_pairs: int
    # Pairs from the same group below the cut.
    missed_pairs: int
    # The groups the recorder makes, with the questions interleaved.
    groups_made: int
    # Questions it puts in a group whose first question asks for something else.
    misplaced: int


@dataclass(frozen=True)
class Pair:
    similarity: float
    a: Question
    b: Question


class Measurement(TypedDict):
    created_at: str
    question_set: str
    embedding_model: str
    questions: list[dict[str, str]]
    similarities: Matrix


def main() -> None:
    parser = argparse.ArgumentParser(description="Measures the cut that groups questions.")
    parser.add_argument("--set", type=Path, default=DEFAULT_SET, help="an uncovered.toml")
    args = parser.parse_args()
    set_path: Path = args.set.resolve()
    questions = load_set(set_path)
    write(measure(questions, set_path), questions)


def load_set(path: Path) -> list[Question]:
    with path.open("rb") as file:
        raw = tomllib.load(file)
    ids = [group["id"] for group in raw["groups"]]
    if len(set(ids)) != len(ids):
        sys.exit("Two groups share an id.")
    questions = [
        Question(group=group["id"], text=text)
        for group in raw["groups"]
        for text in group["questions"]
    ]
    texts = [question.text for question in questions]
    if len(set(texts)) != len(texts):
        sys.exit("A question appears twice.")
    return questions


def measure(questions: Sequence[Question], set_path: Path) -> Measurement:
    headers = {"X-Internal-Secret": required_env("INTERNAL_API_SECRET")}
    base_url = os.environ.get("ASKIT_API_URL", "http://127.0.0.1:8000")
    with httpx.Client(base_url=base_url, headers=headers, timeout=TIMEOUT) as client:
        response = client.post(
            "/eval/similarities", json={"questions": [question.text for question in questions]}
        )
    if response.status_code != 200:
        sys.exit(f"The API answered {response.status_code}: {response.text}")
    body = response.json()
    return {
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "question_set": set_path.relative_to(HERE).as_posix(),
        "embedding_model": body["embedding_model"],
        "questions": [{"group": question.group, "text": question.text} for question in questions],
        "similarities": body["similarities"],
    }


def pairs(count: int) -> Iterator[tuple[int, int]]:
    return ((i, j) for i in range(count) for j in range(i + 1, count))


def interleaved(questions: Sequence[Question]) -> list[int]:
    """The questions' indexes in the order a busy week might bring them: every
    group's first wording, then every second one, and so on."""
    by_group: dict[str, list[int]] = {}
    for index, question in enumerate(questions):
        by_group.setdefault(question.group, []).append(index)
    longest = max((len(indexes) for indexes in by_group.values()), default=0)
    return [
        indexes[turn]
        for turn in range(longest)
        for indexes in by_group.values()
        if turn < len(indexes)
    ]


def group_like_the_recorder(
    similarities: Matrix, order: Sequence[int], cut: float
) -> dict[int, int]:
    """Each question's group, as the index of the group's first question. In
    `order`, a question joins the group whose first question is nearest, if it's
    at or above the cut, or starts a new group (plan, 8.5a2)."""
    firsts: list[int] = []
    group_of: dict[int, int] = {}
    for index in order:
        row = similarities[index]
        nearest = max(firsts, key=row.__getitem__, default=None)
        if nearest is not None and row[nearest] >= cut:
            group_of[index] = nearest
        else:
            firsts.append(index)
            group_of[index] = index
    return group_of


def sweep(
    questions: Sequence[Question], similarities: Matrix, order: Sequence[int], cuts: Sequence[float]
) -> list[CutRow]:
    labels = [question.group for question in questions]
    rows: list[CutRow] = []
    for cut in cuts:
        wrong = missed = 0
        for i, j in pairs(len(questions)):
            is_same = labels[i] == labels[j]
            is_reached = similarities[i][j] >= cut
            wrong += is_reached and not is_same
            missed += is_same and not is_reached
        group_of = group_like_the_recorder(similarities, order, cut)
        rows.append(
            CutRow(
                cut=cut,
                wrong_pairs=wrong,
                missed_pairs=missed,
                groups_made=len(set(group_of.values())),
                misplaced=sum(labels[first] != labels[index] for index, first in group_of.items()),
            )
        )
    return rows


def lowest_safe_cut(questions: Sequence[Question], similarities: Matrix) -> float:
    """The lowest cut, in hundredths, that no pair from different groups reaches."""
    closest = max(
        (
            similarities[i][j]
            for i, j in pairs(len(questions))
            if questions[i].group != questions[j].group
        ),
        default=0.0,
    )
    # Rounded first: 0.57 * 100 is 56.99999999999999, which would floor to 56.
    return (math.floor(round(closest * 100, 9)) + 1) / 100


def closest_across(questions: Sequence[Question], similarities: Matrix, count: int) -> list[Pair]:
    across = [
        Pair(similarities[i][j], questions[i], questions[j])
        for i, j in pairs(len(questions))
        if questions[i].group != questions[j].group
    ]
    return sorted(across, key=lambda pair: pair.similarity, reverse=True)[:count]


def farthest_within(questions: Sequence[Question], similarities: Matrix, count: int) -> list[Pair]:
    within = [
        Pair(similarities[i][j], questions[i], questions[j])
        for i, j in pairs(len(questions))
        if questions[i].group == questions[j].group
    ]
    return sorted(within, key=lambda pair: pair.similarity)[:count]


def render(measurement: Measurement, questions: Sequence[Question]) -> str:
    similarities = measurement["similarities"]
    safe = lowest_safe_cut(questions, similarities)
    cuts = [hundredths / 100 for hundredths in range(LOWEST, HIGHEST + 1)]
    rows = sweep(questions, similarities, interleaved(questions), cuts)
    group_count = len({question.group for question in questions})
    lines = [
        f"# Grouping cut · {measurement['created_at'][:10]}",
        "",
        f"{len(questions)} questions in {group_count} groups "
        f"(`{measurement['question_set']}`), compared with the question vectors of "
        f"`{measurement['embedding_model']}`.",
        "",
        "A question joins a group when its similarity to the group's first question is at or "
        "above the cut (plan, 8.5a2). The groups made below take the questions interleaved: "
        "every group's first wording, then every second one.",
        "",
        f"**Precision first: {safe:.2f}**, the lowest cut no pair of questions from different "
        "groups reaches.",
        "",
        f"| Cut | Pairs across groups at or above it | Pairs within a group below it | "
        f"Groups made (of {group_count}) | Questions in another group |",
        "|---|---|---|---|---|",
    ]
    for row in rows:
        mark = " ←" if math.isclose(row.cut, safe) else ""
        lines.append(
            f"| {row.cut:.2f}{mark} | {row.wrong_pairs} | {row.missed_pairs} | "
            f"{row.groups_made} | {row.misplaced} |"
        )
    lines += [
        "",
        "## The closest pairs across groups",
        "",
        "| Similarity | Question | Question | Groups |",
        "|---|---|---|---|",
    ]
    lines += [
        f"| {pair.similarity:.3f} | {pair.a.text} | {pair.b.text} | "
        f"{pair.a.group} · {pair.b.group} |"
        for pair in closest_across(questions, similarities, LISTED_PAIRS)
    ]
    lines += [
        "",
        "## The farthest pairs within a group",
        "",
        "| Similarity | Question | Question | Group |",
        "|---|---|---|---|",
    ]
    lines += [
        f"| {pair.similarity:.3f} | {pair.a.text} | {pair.b.text} | {pair.a.group} |"
        for pair in farthest_within(questions, similarities, LISTED_PAIRS)
    ]
    return "\n".join(lines) + "\n"


def write(measurement: Measurement, questions: Sequence[Question]) -> None:
    RESULTS.mkdir(exist_ok=True)
    stem = RESULTS / f"{measurement['created_at'][:10]}-grouping"
    json_path, summary_path = stem.with_suffix(".json"), stem.with_suffix(".md")
    json_path.write_text(
        json.dumps(measurement, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    summary_path.write_text(render(measurement, questions), encoding="utf-8")
    print(f"Precision first: {lowest_safe_cut(questions, measurement['similarities']):.2f}")
    print(f"Wrote results/{json_path.name} and results/{summary_path.name}.")


if __name__ == "__main__":
    # The console may not be UTF-8 (Windows); the files always are.
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
