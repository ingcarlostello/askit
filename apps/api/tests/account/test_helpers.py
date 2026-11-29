import pytest

from askit_api.account.helpers import is_recently_verified


@pytest.mark.parametrize(("age", "expected"), [(0, True), (10, True), (11, False), (None, False)])
def test_deleting_the_account_needs_a_first_factor_from_the_last_ten_minutes(
    age: int | None, expected: bool
) -> None:
    assert is_recently_verified(age) is expected
