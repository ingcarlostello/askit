"""The deletion core (plan, 8.4d; ADR 0010), as the owner role, as its scripts
run it: R2 first under the storage lock, then the rows in one commit; a rerun
finishes a run that failed."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.billing.service import BillingRules, BillingService
from askit_api.businesses.service import (
    DemoBusinessError,
    delete_owner_data,
    list_ended_owners,
)
from askit_api.core.db import create_session_factory
from tests.assistant.seed import seed_settings
from tests.billing.seed import seed_checkout, seed_subscription
from tests.conftest import InMemoryStorage, make_settings
from tests.suggestions.seed import seed_business, seed_document

pytestmark = pytest.mark.db

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
OWNER = "user_leaving"
OTHER = "user_staying"


class FailingStorage(InMemoryStorage):
    """R2 failing halfway, as the plan's release check forces it."""

    async def delete_prefix(self, prefix: str) -> int:
        raise RuntimeError("R2 unreachable")


async def scalar(db_engine: AsyncEngine, query: str, **params: object) -> object:
    async with db_engine.connect() as connection:
        return await connection.scalar(text(query), params)


@pytest.fixture
async def two_businesses(db_engine: AsyncEngine, storage: InMemoryStorage) -> tuple[UUID, UUID]:
    """The leaving owner's business, with a link, a document and its original,
    a subscription, a checkout's consent and demo counts; and another's."""
    async with db_engine.begin() as connection:
        leaving = await seed_business(connection, OWNER)
        staying = await seed_business(connection, OTHER)
        for business_id, name in ((leaving, "La Esquina"), (staying, "El Fogón")):
            await seed_settings(connection, business_id, name)
            await seed_document(connection, business_id, "carta.md", ["Risotto de hongos"])
        await connection.execute(
            text("UPDATE businesses SET public_slug = 'la-esquina' WHERE id = :id"),
            {"id": leaving},
        )
        await seed_checkout(connection, OWNER, NOW - timedelta(days=40))
        await seed_subscription(connection, OWNER, status="canceled", ended_at=NOW)
        await connection.execute(
            text("INSERT INTO demo_question_counts VALUES (:owner, '2026-11-20', 3)"),
            {"owner": OWNER},
        )
    storage.objects[f"businesses/{leaving}/documents/a"] = b"original"
    storage.objects[f"businesses/{leaving}/documents/b"] = b"original"
    storage.objects[f"businesses/{staying}/documents/c"] = b"original"
    return leaving, staying


async def delete(db_engine: AsyncEngine, storage: InMemoryStorage, *, with_account: bool) -> object:
    async with create_session_factory(db_engine)() as session:
        return await delete_owner_data(session, storage, OWNER, with_account=with_account, now=NOW)


async def test_deletes_the_business_and_its_originals_and_retires_its_address(
    db_engine: AsyncEngine, storage: InMemoryStorage, two_businesses: tuple[UUID, UUID]
) -> None:
    leaving, staying = two_businesses

    await delete(db_engine, storage, with_account=False)

    assert list(storage.objects) == [f"businesses/{staying}/documents/c"]
    assert await scalar(db_engine, "SELECT count(*) FROM businesses") == 1
    # Every table with the business_id followed by cascade.
    documents = "SELECT count(*) FROM documents WHERE business_id = :id"
    assert await scalar(db_engine, documents, id=leaving) == 0
    assert await scalar(db_engine, "SELECT count(*) FROM chunks") == 1
    assert await scalar(db_engine, "SELECT count(*) FROM assistant_settings") == 1
    assert await scalar(db_engine, "SELECT slug FROM retired_public_slugs") == "la-esquina"
    # Without the account, its billing rows stay, so it can pay again.
    assert await scalar(db_engine, "SELECT count(*) FROM subscriptions") == 1
    assert await scalar(db_engine, "SELECT count(*) FROM deleted_accounts") == 0


async def test_with_the_account_its_rows_go_and_a_tombstone_stays(
    db_engine: AsyncEngine, storage: InMemoryStorage, two_businesses: tuple[UUID, UUID]
) -> None:
    await delete(db_engine, storage, with_account=True)

    for query in (
        "SELECT count(*) FROM accounts",
        "SELECT count(*) FROM subscriptions",
        "SELECT count(*) FROM demo_question_counts",
    ):
        assert await scalar(db_engine, query) == 0, query
    assert await scalar(db_engine, "SELECT user_id FROM deleted_accounts") == OWNER


async def test_r2_failing_leaves_every_row_and_a_rerun_finishes(
    db_engine: AsyncEngine, storage: InMemoryStorage, two_businesses: tuple[UUID, UUID]
) -> None:
    with pytest.raises(RuntimeError):
        await delete(db_engine, FailingStorage(), with_account=True)

    assert await scalar(db_engine, "SELECT count(*) FROM businesses") == 2
    assert await scalar(db_engine, "SELECT count(*) FROM accounts") == 1

    await delete(db_engine, storage, with_account=True)
    await delete(db_engine, storage, with_account=True)

    assert await scalar(db_engine, "SELECT count(*) FROM businesses") == 1
    assert await scalar(db_engine, "SELECT count(*) FROM deleted_accounts") == 1


async def test_never_deletes_a_demo_business(
    db_engine: AsyncEngine, storage: InMemoryStorage, two_businesses: tuple[UUID, UUID]
) -> None:
    async with db_engine.begin() as connection:
        await connection.execute(
            text(
                "UPDATE businesses SET public_slug = NULL, demo_slug = 'la-esquina'"
                " WHERE owner_user_id = :owner"
            ),
            {"owner": OWNER},
        )

    with pytest.raises(DemoBusinessError):
        await delete(db_engine, storage, with_account=True)

    assert len(storage.objects) == 3


async def test_lists_only_the_businesses_whose_plan_ended_over_30_days_ago(
    db_engine: AsyncEngine,
) -> None:
    async with db_engine.begin() as connection:
        for owner in ("user_long_gone", "user_just_left", "user_paying", "user_owner_a"):
            await seed_business(connection, owner)
        await seed_subscription(
            connection, "user_long_gone", status="canceled", ended_at=NOW - timedelta(days=31)
        )
        await seed_subscription(
            connection, "user_just_left", status="canceled", ended_at=NOW - timedelta(days=29)
        )
        await seed_subscription(connection, "user_paying")

    async with create_session_factory(db_engine)() as session:
        billing = BillingService(session, BillingRules.from_settings(make_settings()))
        owners = await list_ended_owners(session, billing, NOW)

    # The comp account (user_owner_a) and the one that never paid aren't ended.
    assert owners == ["user_long_gone"]
