"""The link's address (plan, Phase 8): 3 to 40 lowercase letters and digits,
words joined by single hyphens, and no reserved word unless the owner role
allows it."""

import pytest

from askit_api.businesses.helpers import public_slug_problem


@pytest.mark.parametrize("slug", ["abc", "la-esquina", "tienda-2", "a" * 40])
def test_accepts_lowercase_words_joined_by_single_hyphens(slug: str) -> None:
    assert public_slug_problem(slug, allow_reserved=False) is None


@pytest.mark.parametrize(
    "slug",
    [
        pytest.param("ab", id="too-short"),
        pytest.param("a" * 41, id="too-long"),
        pytest.param("La-Esquina", id="uppercase"),
        pytest.param("la--esquina", id="double-hyphen"),
        pytest.param("-esquina", id="leading-hyphen"),
        pytest.param("esquina-", id="trailing-hyphen"),
        pytest.param("la esquina", id="space"),
        pytest.param("la_esquina", id="underscore"),
        pytest.param("café", id="accent"),
    ],
)
def test_refuses_any_other_address(slug: str) -> None:
    assert public_slug_problem(slug, allow_reserved=False) == "format"


def test_a_reserved_word_needs_the_owner_roles_leave() -> None:
    assert public_slug_problem("help", allow_reserved=False) == "reserved"
    assert public_slug_problem("help", allow_reserved=True) is None
