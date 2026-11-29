"""DELETE /account (plan, 8.7e1; ADR 0011), as askit_app: Polar's customer
first, then the R2 originals, then every row of the account and its business,
leaving a tombstone and the link's retired address. A retry finishes a
deletion that stopped halfway; nothing goes without a recent first factor."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.billing.polar import PaymentsError
from askit_api.billing.router import get_payments
from askit_api.documents.helpers import storage_key
from askit_api.documents.router import get_file_storage
from tests.billing.conftest import FakePayments
from tests.billing.seed import seed_checkout, seed_subscription
from tests.conftest import InMemoryStorage, issue_token
from tests.suggestions.seed import seed_document
from tests.uncovered.seed import add_business, add_chat

pytestmark = pytest.mark.db

# Comp (DASHBOARD_OWNER_IDS), so Account lets it in.
OWNER = "user_owner_a"
OTHER = "user_owner_b"
URL = "/account"


class FailingStorage(InMemoryStorage):
    """R2 failing halfway, as the plan's release check forces it."""

    async def delete_prefix(self, prefix: str) -> int:
        raise RuntimeError("R2 unreachable")


def session(user_id: str = OWNER, *, fva: object = (2, -1)) -> dict[str, str]:
    """A session whose first factor was verified `fva[0]` minutes ago."""
    claims = {"fva": list(fva) if isinstance(fva, tuple) else fva}
    return {"Authorization": f"Bearer {issue_token(user_id, claims=claims)}"}


@pytest.fixture
def payments(app: FastAPI) -> FakePayments:
    payments = FakePayments()
    app.dependency_overrides[get_payments] = lambda: payments
    return payments


async def count(db_engine: AsyncEngine, query: str, **params: object) -> int:
    async with db_engine.connect() as connection:
        found = await connection.scalar(text(query), params)
    assert isinstance(found, int)
    return found


@pytest.fixture
async def owners(db_engine: AsyncEngine, storage: InMemoryStorage) -> tuple[UUID, UUID]:
    """The owner's business at /c/la-esquina with a document and its original
    and a chat, its plan, its checkout's consent and its demo counts; and
    another owner's business, which stays."""
    async with db_engine.begin() as connection:
        leaving = await add_business(connection, OWNER)
        staying = await add_business(connection, OTHER)
        for business_id in (leaving, staying):
            document_id = await seed_document(connection, business_id, "carta.md", ["Risotto"])
            storage.objects[storage_key(business_id, document_id)] = b"# Carta"
            await add_chat(connection, business_id, ["¿Abren el domingo?"])
        await connection.execute(
            text("UPDATE businesses SET public_slug = 'la-esquina' WHERE id = :id"),
            {"id": leaving},
        )
        await seed_checkout(connection, OWNER, datetime.now(UTC) - timedelta(days=20))
        await seed_subscription(connection, OWNER)
        await connection.execute(
            text("INSERT INTO demo_question_counts VALUES (:owner, '2026-11-20', 4)"),
            {"owner": OWNER},
        )
    return leaving, staying


async def test_deletes_everything_of_the_account_and_leaves_its_tombstone(
    client: AsyncClient,
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    payments: FakePayments,
    owners: tuple[UUID, UUID],
) -> None:
    leaving, staying = owners

    response = await client.delete(URL, headers=session())

    assert response.status_code == 204
    assert payments.deleted_customers == [OWNER]
    assert [key.split("/")[1] for key in storage.objects] == [str(staying)]
    for query in (
        "SELECT count(*) FROM documents WHERE business_id = :id",
        "SELECT count(*) FROM chunks WHERE business_id = :id",
        "SELECT count(*) FROM conversations WHERE business_id = :id",
        "SELECT count(*) FROM messages WHERE business_id = :id",
    ):
        assert await count(db_engine, query, id=leaving) == 0, query
        assert await count(db_engine, query, id=staying) > 0, query
    for query in (
        "SELECT count(*) FROM businesses WHERE owner_user_id = :owner",
        "SELECT count(*) FROM accounts WHERE user_id = :owner",
        "SELECT count(*) FROM subscriptions WHERE user_id = :owner",
        "SELECT count(*) FROM demo_question_counts WHERE user_id = :owner",
    ):
        assert await count(db_engine, query, owner=OWNER) == 0, query
    tombstone = "SELECT count(*) FROM deleted_accounts WHERE user_id = :owner"
    assert await count(db_engine, tombstone, owner=OWNER) == 1
    retired = "SELECT count(*) FROM retired_public_slugs WHERE slug = 'la-esquina'"
    assert await count(db_engine, retired) == 1


async def test_once_deleted_the_dashboard_and_account_refuse_its_session(
    client: AsyncClient, payments: FakePayments, owners: tuple[UUID, UUID]
) -> None:
    await client.delete(URL, headers=session())

    for path in ("/businesses/me", URL):
        response = await client.get(path, headers=session())
        assert response.status_code == 403, path
        assert response.json()["error"]["code"] == "ACCOUNT_DELETED", path


@pytest.mark.parametrize("fva", [(11, -1), (-1, -1), None])
async def test_nothing_goes_without_a_first_factor_from_the_last_ten_minutes(
    client: AsyncClient,
    db_engine: AsyncEngine,
    payments: FakePayments,
    owners: tuple[UUID, UUID],
    fva: object,
) -> None:
    response = await client.delete(URL, headers=session(fva=fva))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "REVERIFICATION_REQUIRED"
    assert payments.deleted_customers == []
    assert await count(db_engine, "SELECT count(*) FROM businesses") == 2


async def test_polar_failing_stops_it_before_anything_of_askit_goes(
    client: AsyncClient,
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    payments: FakePayments,
    owners: tuple[UUID, UUID],
) -> None:
    payments.error = PaymentsError("status 500")

    response = await client.delete(URL, headers=session())

    assert response.status_code == 500
    assert len(storage.objects) == 2
    assert await count(db_engine, "SELECT count(*) FROM businesses") == 2
    assert await count(db_engine, "SELECT count(*) FROM deleted_accounts") == 0


async def test_a_retry_finishes_a_deletion_that_stopped_halfway(
    app: FastAPI,
    client: AsyncClient,
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    payments: FakePayments,
    owners: tuple[UUID, UUID],
) -> None:
    app.dependency_overrides[get_file_storage] = FailingStorage
    failed = await client.delete(URL, headers=session())
    assert failed.status_code == 500
    assert await count(db_engine, "SELECT count(*) FROM businesses") == 2

    app.dependency_overrides[get_file_storage] = lambda: storage
    finished = await client.delete(URL, headers=session())
    # Its session outlived the deletion, as when Clerk's step fails (8.7e2).
    repeated = await client.delete(URL, headers=session())

    assert (finished.status_code, repeated.status_code) == (204, 204)
    assert await count(db_engine, "SELECT count(*) FROM businesses") == 1
    assert await count(db_engine, "SELECT count(*) FROM deleted_accounts") == 1


async def test_a_demo_business_owner_is_refused_before_anything_goes(
    client: AsyncClient,
    db_engine: AsyncEngine,
    payments: FakePayments,
    owners: tuple[UUID, UUID],
) -> None:
    leaving, _ = owners
    async with db_engine.begin() as connection:
        await connection.execute(
            text(
                "UPDATE businesses SET public_slug = NULL, demo_slug = 'la-esquina' WHERE id = :id"
            ),
            {"id": leaving},
        )

    response = await client.delete(URL, headers=session())

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "DEMO_BUSINESS_OWNER"
    assert payments.deleted_customers == []
    assert await count(db_engine, "SELECT count(*) FROM businesses") == 2


async def test_an_account_without_a_dashboard_deletes_nothing(
    client: AsyncClient, payments: FakePayments, owners: tuple[UUID, UUID]
) -> None:
    response = await client.delete(URL, headers=session("user_demo_only"))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "DASHBOARD_NOT_AVAILABLE"
    assert payments.deleted_customers == []
