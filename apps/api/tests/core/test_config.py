import pytest
from pydantic import ValidationError

from askit_api.core.config import Settings
from tests.conftest import make_settings


def with_owners(value: str) -> Settings:
    """The test settings with DASHBOARD_OWNER_IDS as the environment gives it: text."""
    return Settings(**{**make_settings().model_dump(), "dashboard_owner_ids": value})


def test_reads_the_dashboard_owners_as_comma_separated_clerk_ids() -> None:
    settings = with_owners(" user_3Leueb , user_3Ly4VD ")

    assert settings.dashboard_owner_ids == ["user_3Leueb", "user_3Ly4VD"]


@pytest.mark.parametrize(
    ("case", "value"),
    [
        ("no owner at all", ""),
        ("only commas", " , "),
        ("an email instead of an id", "carlos@example.com"),
        ("an id from another provider", "auth0|123"),
    ],
)
def test_refuses_to_start_without_valid_dashboard_owners(case: str, value: str) -> None:
    with pytest.raises(ValidationError):
        with_owners(value)
