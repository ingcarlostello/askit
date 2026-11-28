"""The API with and without Resend's key (plan, 8.6b): it always starts, and
without the key it sends no warning."""

from pydantic import SecretStr

from askit_api.email.resend import ResendEmailSender
from askit_api.main import create_app
from tests.conftest import make_settings


def test_without_the_key_the_api_starts_with_no_sender() -> None:
    settings = make_settings()

    assert settings.resend_api_key is None
    assert create_app(settings).state.email_sender is None


def test_an_empty_key_counts_as_none() -> None:
    settings = make_settings().model_validate(
        {**make_settings().model_dump(), "resend_api_key": ""}
    )

    assert settings.resend_api_key is None


def test_with_the_key_it_sends_through_resend_from_askit() -> None:
    settings = make_settings().model_copy(update={"resend_api_key": SecretStr("re_test")})

    assert isinstance(create_app(settings).state.email_sender, ResendEmailSender)
    assert settings.email_from == "Askit <hola@askit.site>"
