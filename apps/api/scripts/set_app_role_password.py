"""Gives the app role a login and a new random password, then prints the
DATABASE_URL the API should use with it.

Run it once per database (each Neon branch), after the first migration, as the
owner role:

    uv run --env-file .env python scripts/set_app_role_password.py

It reads MIGRATIONS_DATABASE_URL and writes only the new URL to stdout, so the
output can go straight to a file or a platform's variables. Running it again
rotates the password.
"""

import asyncio
import secrets
import sys
from typing import Final

from sqlalchemy import text
from sqlalchemy.engine import make_url

from askit_api.core.config import MigrationSettings
from askit_api.core.db import create_engine

APP_ROLE: Final = "askit_app"


async def set_app_role_password(owner_url: str) -> str:
    password = secrets.token_urlsafe(32)
    engine = create_engine(owner_url)
    async with engine.begin() as connection:
        # ALTER ROLE takes no bind parameters: format() quotes the values in SQL.
        statement = await connection.scalar(
            text(
                "SELECT format('ALTER ROLE %I WITH LOGIN PASSWORD %L',"
                " CAST(:role AS text), CAST(:password AS text))"
            ),
            {"role": APP_ROLE, "password": password},
        )
        await connection.exec_driver_sql(str(statement))
    await engine.dispose()
    app_url = make_url(owner_url).set(username=APP_ROLE, password=password)
    return app_url.render_as_string(hide_password=False)


if __name__ == "__main__":
    url = asyncio.run(set_app_role_password(MigrationSettings().migrations_database_url))
    sys.stdout.write(url + "\n")
