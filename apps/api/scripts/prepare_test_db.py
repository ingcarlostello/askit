"""Gets the Postgres of test-db/compose.yaml ready for the API tests: runs the
migrations as the owner, gives askit_app a login (as docs/DEPLOYMENT.md does
for a Neon branch) and writes the two URLs the tests need to .env.test.

    docker compose -f test-db/compose.yaml up -d --wait
    uv run python scripts/prepare_test_db.py
    uv run --env-file .env.test pytest

Only ever that local container: its owner URL is fixed here and never read
from the environment, so this script can't rotate a password on Neon.
"""

import asyncio
import sys
from pathlib import Path
from typing import Final

from alembic import command
from alembic.config import Config
from set_app_role_password import set_app_role_password

API_DIR: Final = Path(__file__).resolve().parents[1]
# The owner role of test-db/init.sql, on the port of test-db/compose.yaml. An IP,
# not localhost: on Windows, localhost tries IPv6 first, where nothing listens,
# and every new connection waits for that refusal.
OWNER_URL: Final = "postgresql://askit_owner:askit_owner@127.0.0.1:55432/askit"
ENV_FILE: Final = API_DIR / ".env.test"


def migrate(owner_url: str) -> None:
    config = Config(str(API_DIR / "alembic.ini"))
    config.attributes["database_url"] = owner_url
    command.upgrade(config, "head")


if __name__ == "__main__":
    # Outside the event loop: the migrations start one of their own.
    migrate(OWNER_URL)
    app_url = asyncio.run(set_app_role_password(OWNER_URL))
    ENV_FILE.write_text(
        f"TEST_DATABASE_URL={OWNER_URL}\nTEST_APP_DATABASE_URL={app_url}\n", encoding="utf-8"
    )
    sys.stdout.write(f"Wrote {ENV_FILE.name}: run `uv run --env-file .env.test pytest`\n")
