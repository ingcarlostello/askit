from typing import Annotated, Final

from fastapi import Request
from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode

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
