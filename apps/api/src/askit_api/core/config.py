from dataclasses import dataclass
from typing import Annotated, Final, Self
from uuid import UUID

from fastapi import Request
from pydantic import Field, SecretStr, StringConstraints, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

from askit_api.billing.signature import signing_keys
from askit_api.llm.pricing import DeepSeekModel

# Long enough that it can't be guessed; generate it with `openssl rand -hex 32`.
INTERNAL_SECRET_MIN_LENGTH: Final = 32

# A Clerk user id, as in a session token's `sub`: "user_" and then letters,
# digits or underscores. It catches an email or a name pasted by mistake.
CLERK_USER_ID_PATTERN: Final = r"^user_\w+$"
ClerkUserId = Annotated[str, StringConstraints(pattern=CLERK_USER_ID_PATTERN)]


@dataclass(frozen=True)
class PolarSettings:
    """Polar's four settings, once all of them are set (Settings.polar)."""

    api_url: str
    access_token: SecretStr
    webhook_secret: SecretStr
    product_id: UUID


class Settings(BaseSettings):
    """Runtime configuration, validated at startup: the API refuses to start
    with a missing or malformed variable. Read env only through this class."""

    # A refusal names the variable, never its value: the values hold secrets,
    # and a check across variables would print all of them.
    model_config = SettingsConfigDict(hide_input_in_errors=True)

    # Connection as the app role, which doesn't own the tables (rules, 16).
    database_url: str = Field(min_length=1)
    # Shared with the web server: proves a server-to-server call is ours.
    internal_api_secret: SecretStr = Field(min_length=INTERNAL_SECRET_MIN_LENGTH)
    # Comma-separated, e.g. "http://localhost:3000,https://askit.site". Also the
    # origins allowed to have issued a Clerk session token (its `azp` claim).
    allowed_origins: Annotated[list[str], NoDecode] = Field(min_length=1)
    # Public keys of the Clerk instance that signs session tokens (rules, 8).
    clerk_jwks_url: str = Field(pattern=r"^https://\S+$")
    # Cloudflare R2: the private bucket for the original files (rules, 16).
    r2_account_id: str = Field(min_length=1)
    r2_access_key_id: SecretStr = Field(min_length=1)
    r2_secret_access_key: SecretStr = Field(min_length=1)
    r2_bucket: str = Field(min_length=1)
    # Storage per account in MB (1 MB = 1,048,576 bytes), originals included
    # (plan, 10.3). An environment variable so production can tune it (rules, 10).
    max_storage_mb: int = Field(gt=0)
    # Voyage AI, the embedding provider (rules, 17). Only the API holds it.
    voyage_api_key: SecretStr = Field(min_length=1)
    # DeepSeek, the LLM that writes the answers (rules, 17). Only the API holds it.
    deepseek_api_key: SecretStr = Field(min_length=1)
    # Only models whose price Askit knows (llm.pricing), so every answer's cost is.
    deepseek_model: DeepSeekModel
    # How close a passage must be to the question (cosine similarity) to count
    # as found (plan, section 6). An environment variable so production can tune
    # it (rules, 10). Below it for every passage, the model isn't called.
    similarity_threshold: float = Field(gt=0, lt=1)
    # Questions a signed-up account can ask the public demo per day; the count
    # starts again at 00:00 UTC (plan, 10.3). An environment variable so
    # production can tune it (rules, 10).
    demo_questions_per_day: int = Field(gt=0)
    # Questions each business can ask Test my bot per day, every account
    # included; the count starts again at 00:00 UTC (plan, 10.3). An environment
    # variable so production can tune it (rules, 10).
    test_questions_per_day: int = Field(gt=0)
    # How long the spam guard blocks a visitor, and bars new visitors from that
    # IP on that business (plan, 10.3). An environment variable so production
    # can tune it (rules, 10).
    spam_block_minutes: int = Field(gt=0)
    # Questions each business's customers can ask a month, from its link and
    # widget, refusals included (plan, 10.3). An environment variable so
    # production can tune it (rules, 10).
    monthly_question_limit: int = Field(gt=0)
    # Signs the visitor tokens (plan, 8.2; ADR 0008). Its own secret, never the
    # internal one's value; generate it with `openssl rand -hex 32`.
    visitor_token_secret: SecretStr = Field(min_length=INTERNAL_SECRET_MIN_LENGTH)
    # Comma-separated Clerk user ids: the accounts the dashboard is open to
    # (plan, 7g). Until the Pro subscription (Phase 8), anyone else signed in
    # only has the demo.
    dashboard_owner_ids: Annotated[list[ClerkUserId], NoDecode] = Field(min_length=1)
    # Polar, billing's source of truth (plan, 8.4): all four or none. Without
    # them billing isn't configured here, and its webhook doesn't exist. The
    # API's address, sandbox or production; an organization access token; the
    # webhook endpoint's secret; and the Pro product.
    polar_api_url: str | None = Field(default=None, pattern=r"^https://\S+$")
    polar_access_token: SecretStr | None = None
    polar_webhook_secret: SecretStr | None = None
    polar_product_id: UUID | None = None
    # Until Polar approves the account, only BILLING_TESTER_IDS can pay; true
    # opens billing to everyone (plan, 8.4). It needs Polar's settings.
    billing_enabled: bool = False
    # Comma-separated Clerk user ids that can pay while billing is off. Never a
    # comp account: comp has the dashboard without paying.
    billing_tester_ids: Annotated[list[ClerkUserId], NoDecode] = Field(default_factory=list)
    # Development only: registers the evaluation endpoint, which compares
    # configurations (rules, 1). Never set in production, where the endpoint
    # then doesn't exist at all.
    eval_endpoint_enabled: bool = False
    # Development only: serves /docs and /redoc. Never set in production, where
    # they don't exist; /openapi.json stays, for the web's types.
    api_docs_enabled: bool = False
    # Development only: lets an owner allow http://localhost and
    # http://127.0.0.1, with any port, as sites for the widget, so a local page
    # can host it (plan, 8.3). Never set in production.
    widget_local_origins: bool = False
    # Sentry, where unexpected errors are reported (rules, 15). Unset or empty,
    # nothing is sent: local development and tests.
    sentry_dsn: str | None = Field(default=None, pattern=r"^https://\S+$")
    # What Sentry files the errors under: "production" in Railway.
    sentry_environment: str = Field(default="development", min_length=1)
    # The deployed commit, which Railway sets on every deploy from GitHub: the
    # release Sentry files the errors under. Unset locally.
    railway_git_commit_sha: str | None = None
    # Resend, which sends the 80 % and 100 % warnings (plan, 8.6b): a key with
    # sending access for askit.site only. Without it the API still starts, and
    # logs that it skips every warning (main.create_app).
    resend_api_key: SecretStr | None = None
    # The sender, on the domain verified in Resend. Replies go to hola@askit.site,
    # which forwards to the owner (docs/DEPLOYMENT.md).
    email_from: str = Field(default="Askit <hola@askit.site>", min_length=1)

    @field_validator(
        "sentry_dsn",
        "railway_git_commit_sha",
        "resend_api_key",
        "polar_api_url",
        "polar_access_token",
        "polar_webhook_secret",
        "polar_product_id",
        mode="before",
    )
    @classmethod
    def empty_as_unset(cls, value: object) -> object:
        return value or None

    @field_validator("allowed_origins", "dashboard_owner_ids", "billing_tester_ids", mode="before")
    @classmethod
    def split_comma_separated(cls, value: object) -> object:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @field_validator("polar_webhook_secret")
    @classmethod
    def is_polar_webhook_secret(cls, value: SecretStr | None) -> SecretStr | None:
        # Refused at startup, not on Polar's first delivery.
        if value is not None:
            signing_keys(value.get_secret_value())
        return value

    @model_validator(mode="after")
    def check_billing(self) -> Self:
        polar_values = (
            self.polar_api_url,
            self.polar_access_token,
            self.polar_webhook_secret,
            self.polar_product_id,
        )
        if any(value is None for value in polar_values) and any(
            value is not None for value in polar_values
        ):
            raise ValueError(
                "POLAR_API_URL, POLAR_ACCESS_TOKEN, POLAR_WEBHOOK_SECRET and POLAR_PRODUCT_ID"
                " go together: set all four or none"
            )
        if self.billing_enabled and self.polar is None:
            raise ValueError("BILLING_ENABLED needs Polar's four settings")
        if set(self.billing_tester_ids) & set(self.dashboard_owner_ids):
            raise ValueError("BILLING_TESTER_IDS can't name a comp account of DASHBOARD_OWNER_IDS")
        return self

    @property
    def polar(self) -> PolarSettings | None:
        """Polar's settings, or None when billing isn't configured here."""
        if (
            self.polar_api_url is None
            or self.polar_access_token is None
            or self.polar_webhook_secret is None
            or self.polar_product_id is None
        ):
            return None
        return PolarSettings(
            api_url=self.polar_api_url,
            access_token=self.polar_access_token,
            webhook_secret=self.polar_webhook_secret,
            product_id=self.polar_product_id,
        )


def get_settings(request: Request) -> Settings:
    """Dependency: the settings the app was created with (tests pass their own)."""
    settings: Settings = request.app.state.settings
    return settings


class MigrationSettings(BaseSettings):
    """Only Alembic reads this: migrations run as the role that owns the tables."""

    migrations_database_url: str = Field(min_length=1)


class LaunchEmailSettings(BaseSettings):
    """Only scripts/send_launch_email.py reads this (plan, 7k), which runs with
    the owner role's URL and none of the API's other variables."""

    # Resend, the email provider (rules, 8): a key with sending access only.
    resend_api_key: SecretStr = Field(min_length=1)
    # The sender, on the domain verified in Resend. Replies go to hola@askit.site,
    # which forwards to the owner (docs/DEPLOYMENT.md).
    email_from: str = Field(default="Askit <hola@askit.site>", min_length=1)
    # The demo's questions a day, which the email mentions (plan, 10.3).
    demo_questions_per_day: int = Field(gt=0)
