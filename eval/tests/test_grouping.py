"""How the grouping cut is measured (plan, 8.5a1): pure functions over a set of
questions and their similarities, with no call to the API."""

import tomllib
from pathlib import Path

from grouping import (
    CutRow,
    Question,
    group_like_the_recorder,
    interleaved,
    load_set,
    lowest_safe_cut,
    sweep,
)

SET = Path(__file__).resolve().parents[1] / "businesses" / "la-terraza" / "uncovered.toml"

QUESTIONS = [
    Question("parking", "¿Tienen parqueadero?"),
    Question("parking", "Is there parking nearby?"),
    Question("bike-parking", "¿Dónde puedo dejar la bicicleta?"),
]
SIMILARITIES = [
    [1.0, 0.82, 0.71],
    [0.82, 1.0, 0.64],
    [0.71, 0.64, 1.0],
]


def test_the_safe_cut_is_the_next_hundredth_above_the_closest_pair_across_groups() -> None:
    assert lowest_safe_cut(QUESTIONS, SIMILARITIES) == 0.72


def test_the_safe_cut_clears_a_pair_that_sits_on_a_hundredth() -> None:
    # 0.57 * 100 is 56.99999999999999 in binary: the cut must still be 0.58.
    similarities = [[1.0, 0.57], [0.57, 1.0]]
    questions = [Question("a", "a1"), Question("b", "b1")]

    assert lowest_safe_cut(questions, similarities) == 0.58


def test_a_question_joins_the_nearest_first_question_at_or_above_the_cut() -> None:
    assert group_like_the_recorder(SIMILARITIES, [0, 1, 2], 0.72) == {0: 0, 1: 0, 2: 2}
    assert group_like_the_recorder(SIMILARITIES, [0, 1, 2], 0.71) == {0: 0, 1: 0, 2: 0}


def test_a_group_is_compared_through_its_first_question_only() -> None:
    # The bike question comes first: the parking question joins it, and the
    # English one, far from the bike, starts a group of its own.
    assert group_like_the_recorder(SIMILARITIES, [2, 0, 1], 0.70) == {2: 2, 0: 2, 1: 1}


def test_interleaving_takes_one_wording_of_every_group_per_turn() -> None:
    questions = [
        Question("a", "a1"),
        Question("a", "a2"),
        Question("a", "a3"),
        Question("b", "b1"),
        Question("c", "c1"),
        Question("c", "c2"),
    ]

    assert interleaved(questions) == [0, 3, 4, 1, 5, 2]


def test_the_sweep_counts_wrong_and_missed_pairs_and_the_groups_made() -> None:
    rows = sweep(QUESTIONS, SIMILARITIES, [0, 1, 2], [0.70, 0.72, 0.83])

    assert rows == [
        CutRow(cut=0.70, wrong_pairs=1, missed_pairs=0, groups_made=1, misplaced=1),
        CutRow(cut=0.72, wrong_pairs=0, missed_pairs=0, groups_made=2, misplaced=0),
        CutRow(cut=0.83, wrong_pairs=0, missed_pairs=1, groups_made=3, misplaced=0),
    ]


def test_the_set_has_unique_groups_each_with_two_wordings_or_more() -> None:
    questions = load_set(SET)
    with SET.open("rb") as file:
        groups = tomllib.load(file)["groups"]

    assert len(groups) == len({group["id"] for group in groups})
    assert all(len(group["questions"]) >= 2 for group in groups)
    assert len(questions) == sum(len(group["questions"]) for group in groups)
