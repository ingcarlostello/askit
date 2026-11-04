from collections.abc import AsyncIterator
from typing import Final
from uuid import UUID

from fastapi import Request
from sqlalchemy import Connection, MetaData, event, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, Session, SessionTransaction

# Stable constraint names, so Alembic migrations can refer to them. Multi-column
# unique and foreign keys name every column; single-column names are unchanged.
NAMING_CONVENTION: Final = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_N_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

# Where a session keeps the business it works for (see bind_business).
BUSINESS_ID_KEY: Final = "business_id"
# The parameterized form of SET LOCAL: the value ends with the transaction, so
# it never reaches the next request through the connection pool (rules, 16).
SET_BUSINESS: Final = text("SELECT set_config('app.business_id', :business_id, true)")


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


class BusinessScopedSession(Session):
    """The sync session behind every AsyncSession of the app. It re-applies the
    bound business at the start of each transaction, so the scope survives the
    commits a service makes in the middle of a request."""


@event.listens_for(BusinessScopedSession, "after_begin")
def _scope_transaction(
    session: Session, _transaction: SessionTransaction, connection: Connection
) -> None:
    business_id = session.info.get(BUSINESS_ID_KEY)
    if isinstance(business_id, UUID):
        connection.execute(SET_BUSINESS, {"business_id": str(business_id)})


def to_asyncpg_url(database_url: str) -> URL:
    """Turns the libpq-style URL that Neon gives (postgresql://…?sslmode=require
    &channel_binding=require) into one the asyncpg driver accepts."""
    url = make_url(database_url)
    query = dict(url.query)
    sslmode = query.pop("sslmode", None)
    # asyncpg has no such option; it negotiates SCRAM on its own.
    query.pop("channel_binding", None)
    if sslmode is not None:
        query["ssl"] = sslmode
    return url.set(drivername="postgresql+asyncpg", query=query)


def create_engine(database_url: str) -> AsyncEngine:
    # hide_parameters keeps bound values (names, emails) out of errors and logs.
    return create_async_engine(
        to_asyncpg_url(database_url),
        pool_pre_ping=True,
        hide_parameters=True,
    )


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    # expire_on_commit=False: services commit mid-request and keep using their
    # objects; reloading them after a commit would be a hidden async query.
    return async_sessionmaker(
        engine, expire_on_commit=False, sync_session_class=BusinessScopedSession
    )


async def bind_business(session: AsyncSession, business_id: UUID) -> None:
    """Scopes the session to one business. Row-Level Security then shows and
    accepts only that business's rows, in this transaction and every later one.

    Bind once, at the start of the request, before any savepoint: one session
    works for one business only.
    """
    is_open = session.in_transaction()
    session.info[BUSINESS_ID_KEY] = business_id
    # A transaction already open (e.g. the lookup that found the business)
    # began before the binding, so it is scoped here; later ones by the listener.
    if is_open:
        await session.execute(SET_BUSINESS, {"business_id": str(business_id)})


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    session_factory: async_sessionmaker[AsyncSession] = request.app.state.session_factory
    async with session_factory() as session:
        yield session
