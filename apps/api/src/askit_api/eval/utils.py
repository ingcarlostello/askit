"""Generic pure functions (rules, 9)."""

import math
from collections.abc import Sequence


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    """The cosine of the angle between two vectors of the same size: 1 minus
    pgvector's cosine distance (`<=>`). 0 when either vector is all zeros."""
    dot = math.fsum(x * y for x, y in zip(a, b, strict=True))
    norms = math.sqrt(math.fsum(x * x for x in a)) * math.sqrt(math.fsum(y * y for y in b))
    return dot / norms if norms else 0.0


def similarity_matrix(vectors: Sequence[Sequence[float]]) -> list[list[float]]:
    """Every pair's cosine similarity: row i, column j for vectors i and j."""
    return [[cosine_similarity(a, b) for b in vectors] for a in vectors]
