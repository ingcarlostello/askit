import pytest

from askit_api.eval.utils import cosine_similarity, similarity_matrix


@pytest.mark.parametrize(
    ("a", "b", "similarity"),
    [
        pytest.param([1.0, 0.0], [2.0, 0.0], 1.0, id="same-direction"),
        pytest.param([1.0, 0.0], [0.0, 3.0], 0.0, id="perpendicular"),
        pytest.param([1.0, 0.0], [-1.0, 0.0], -1.0, id="opposite"),
        pytest.param([3.0, 4.0], [4.0, 3.0], 0.96, id="close"),
        pytest.param([0.0, 0.0], [1.0, 0.0], 0.0, id="a-zero-vector"),
    ],
)
def test_the_cosine_similarity_of_two_vectors(
    a: list[float], b: list[float], similarity: float
) -> None:
    assert cosine_similarity(a, b) == pytest.approx(similarity)


def test_the_matrix_compares_every_pair_both_ways() -> None:
    matrix = similarity_matrix([[1.0, 0.0], [3.0, 4.0], [0.0, 1.0]])

    assert matrix == [
        pytest.approx([1.0, 0.6, 0.0]),
        pytest.approx([0.6, 1.0, 0.8]),
        pytest.approx([0.0, 0.8, 1.0]),
    ]
