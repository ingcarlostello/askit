"""The owner's time zone (plan, 8.6): only IANA names tzdata knows."""

import pytest

from askit_api.core.time_zones import is_time_zone


@pytest.mark.parametrize("name", ["America/Bogota", "Asia/Kolkata", "UTC", "Europe/Madrid"])
def test_knows_iana_names(name: str) -> None:
    assert is_time_zone(name)


@pytest.mark.parametrize(
    "name", ["", "Mars/Olympus", "america/bogota", "../../etc/passwd", "GMT-5 ", "Bogota"]
)
def test_refuses_anything_else(name: str) -> None:
    assert not is_time_zone(name)
