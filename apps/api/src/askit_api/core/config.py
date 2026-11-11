from typing import Annotated, Final

from fastapi import Request
from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode

from askit_api.llm.pricing import DeepSeekModel

# Long enough that it can't be guessed; generate it with `openssl rand -hex 32`.
INTERNAL_SECRET_MIN_LENGTH: Final = 32


class Settings(BaseSettings):
    """Runtime configuration, validated at startup: the API refuses to start
    with a missing or malformed variable. Read env only through this class."""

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
    # Development only: registers the evaluation endpoint, which compares
    # configurations (rules, 1). Never set in production, where the endpoint
    # then doesn't exist at all.
    eval_endpoint_enabled: bool = False

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def split_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value


def get_settings(request: Request) -> Settings:
    """Dependency: the settings the app was created with (tests pass their own)."""
    settings: Settings = request.app.state.settings
    return settings


class MigrationSettings(BaseSettings):
    """Only Alembic reads this: migrations run as the role that owns the tables."""

    migrations_database_url: str = Field(min_length=1)
