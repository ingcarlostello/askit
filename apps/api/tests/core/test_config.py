import pytest
from pydantic import ValidationError

from askit_api.core.config import Settings
from tests.billing.conftest import POLAR_SECRET, PRO_PRODUCT_ID
from tests.conftest import make_settings

# Polar's four settings, as the environment gives them: text.
POLAR = {
    "polar_api_url": "https://sandbox-api.polar.sh",
    "polar_access_token": "polar_oat_test",
    "polar_webhook_secret": POLAR_SECRET,
    "polar_product_id": str(PRO_PRODUCT_ID),
}


def with_owners(value: str) -> Settings:
    """The test settings with DASHBOARD_OWNER_IDS as the environment gives it: text."""
    return Settings(**{**make_settings().model_dump(), "dashboard_owner_ids": value})


def with_env(**values: str) -> Settings:
    return Settings(**{**make_settings().model_dump(), **values})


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


def test_without_polars_settings_billing_isnt_configured() -> None:
    settings = with_env(**dict.fromkeys(POLAR, ""))

    assert settings.polar is None
    assert settings.billing_enabled is False
    assert settings.billing_tester_ids == []


def test_reads_polars_four_settings_together() -> None:
    polar = with_env(**POLAR).polar

    assert polar is not None
    assert polar.product_id == PRO_PRODUCT_ID
    assert polar.webhook_secret.get_secret_value() == POLAR_SECRET


@pytest.mark.parametrize("missing", list(POLAR))
def test_refuses_to_start_with_only_some_of_polars_settings(missing: str) -> None:
    with pytest.raises(ValidationError, match="set all four or none"):
        with_env(**{**POLAR, missing: ""})


def test_refuses_a_webhook_secret_that_isnt_polars_kind() -> None:
    with pytest.raises(ValidationError, match="polar_webhook_secret"):
        with_env(**{**POLAR, "polar_webhook_secret": "not-a-secret!"})


def test_refuses_to_open_billing_without_polar() -> None:
    with pytest.raises(ValidationError, match="BILLING_ENABLED needs Polar"):
        with_env(billing_enabled="true")


def test_reads_the_billing_testers_as_comma_separated_clerk_ids() -> None:
    settings = with_env(**POLAR, billing_tester_ids=" user_tester , user_other ")

    assert settings.billing_tester_ids == ["user_tester", "user_other"]


def test_refuses_a_billing_tester_that_is_a_comp_account() -> None:
    with pytest.raises(ValidationError, match="comp account"):
        with_env(**POLAR, billing_tester_ids="user_tester,user_owner_a")


def test_a_refusal_never_prints_a_value() -> None:
    with pytest.raises(ValidationError) as one_variable:
        with_env(internal_api_secret="short-secret")
    # A check across variables sees all of them, secrets included.
    with pytest.raises(ValidationError) as across_variables:
        with_env(**{**POLAR, "polar_product_id": ""})

    assert "short-secret" not in str(one_variable.value)
    assert "polar_oat_test" not in str(across_variables.value)
