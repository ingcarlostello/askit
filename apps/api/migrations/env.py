import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import create_async_engine

from askit_api.assistant import models as assistant_models  # noqa: F401  (registers the tables)
from askit_api.billing import models as billing_models  # noqa: F401  (registers the tables)
from askit_api.businesses import models as business_models  # noqa: F401  (registers the tables)
from askit_api.conversations import models as conversation_models  # noqa: F401  (registers the tables)
from askit_api.core.config import MigrationSettings
from askit_api.core.db import Base, to_asyncpg_url
from askit_api.demo import models as demo_models  # noqa: F401  (registers the tables)
from askit_api.documents import models as document_models  # noqa: F401  (registers the tables)
from askit_api.limits import models as limit_models  # noqa: F401  (registers the tables)
from askit_api.suggestions import models as suggestion_models  # noqa: F401  (registers the tables)
from askit_api.waitlist import models as waitlist_models  # noqa: F401  (registers the tables)

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_database_url() -> str:
    """Migrations run as the role that owns the tables, never as the app role.
    Tests pass their own URL through `config.attributes`."""
    url = config.attributes.get("database_url")
    if isinstance(url, str):
        return url
    return MigrationSettings().migrations_database_url


def run_migrations_offline() -> None:
    """Prints the SQL instead of running it (`alembic upgrade head --sql`)."""
    context.configure(
        url=to_asyncpg_url(get_database_url()),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    engine = create_async_engine(to_asyncpg_url(get_database_url()), poolclass=pool.NullPool)
    async with engine.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await engine.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
