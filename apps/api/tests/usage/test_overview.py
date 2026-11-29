"""Overview, the dashboard's home (plan, 8.6a2), through the API as askit_app
with Row-Level Security: the customers' figures, the setup checklist, "Not
covered yet" and the latest questions. The clock is fixed in November."""

from datetime import UTC, date, datetime, timedelta
from uuid import UUID

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.limits.dependencies import get_now
from tests.conftest import bearer
from tests.uncovered.seed import Asked, GroupSetup, add_business, add_group
from tests.usage.seed import add_question, set_test_count

pytestmark = pytest.mark.db

NOW = datetime(2026, 11, 28, 15, 0, tzinfo=UTC)
BOGOTA = {"tz": "America/Bogota"}
NOTHING_DONE = {
    "has_ready_document": False,
    "has_name_and_greeting": False,
    "has_contact": False,
    "has_tested": False,
    "is_shared": False,
}


def ago(*, days: float = 0, hours: float = 0) -> datetime:
    return NOW - timedelta(days=days, hours=hours)


@pytest.fixture(autouse=True)
def clock(app: FastAPI) -> None:
    app.dependency_overrides[get_now] = lambda: NOW


@pytest.fixture
async def esquina(db_engine: AsyncEngine) -> UUID:
    async with db_engine.begin() as connection:
        return await add_business(connection, "user_owner_a")


async def overview(client: AsyncClient) -> dict[str, object]:
    response = await client.get("/overview", params=BOGOTA, headers=bearer())
    assert response.status_code == 200
    body: dict[str, object] = response.json()
    return body


async def test_a_first_visit_has_nothing_yet_and_every_day_of_the_period(
    client: AsyncClient, esquina: UUID
) -> None:
    body = await overview(client)

    assert body["results"] == {"answered": 0, "not_documented": 0, "off_topic": 0}
    assert body["checklist"] == NOTHING_DONE
    assert (body["uncovered"], body["latest"], body["today"]) == ([], [], "2026-11-28")
    days = body["days"]
    assert isinstance(days, list)
    assert len(days) == 31
    assert not any(day["questions"] for day in days)


async def test_the_checklist_follows_each_feature(
    client: AsyncClient, db_engine: AsyncEngine, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        await connection.execute(
            text(
                "INSERT INTO assistant_settings (business_id, name, greeting_es, contact_kind,"
                " contact_value) VALUES (:id, 'La Esquina', 'Hola', 'whatsapp', '+573001234567')"
            ),
            {"id": esquina},
        )
        await connection.execute(
            text(
                "INSERT INTO documents (business_id, file_name, format, source, size_bytes,"
                " status) VALUES (:id, 'carta.pdf', 'pdf', 'upload', 1024, 'ready')"
            ),
            {"id": esquina},
        )
        await set_test_count(connection, esquina, date(2026, 11, 2), 1)
        await connection.execute(
            text("UPDATE businesses SET public_slug = 'la-esquina' WHERE id = :id"),
            {"id": esquina},
        )
        await connection.execute(
            text("INSERT INTO channel_settings (business_id, link_enabled) VALUES (:id, true)"),
            {"id": esquina},
        )

    assert (await overview(client))["checklist"] == dict.fromkeys(NOTHING_DONE, True)


async def test_a_widget_without_a_site_and_a_document_still_processing_don_t_count(
    client: AsyncClient, db_engine: AsyncEngine, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        # A name with no greeting in either language.
        await connection.execute(
            text("INSERT INTO assistant_settings (business_id, name) VALUES (:id, 'La Esquina')"),
            {"id": esquina},
        )
        await connection.execute(
            text(
                "INSERT INTO documents (business_id, file_name, format, source, size_bytes)"
                " VALUES (:id, 'carta.pdf', 'pdf', 'upload', 1024)"
            ),
            {"id": esquina},
        )
        await connection.execute(
            text("INSERT INTO channel_settings (business_id, widget_enabled) VALUES (:id, true)"),
            {"id": esquina},
        )

    assert (await overview(client))["checklist"] == NOTHING_DONE


async def test_not_covered_yet_is_the_most_asked_open_groups_not_in_the_documents(
    client: AsyncClient, db_engine: AsyncEngine, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        parking = await add_group(
            connection,
            esquina,
            # Months ago too: every question counts, not only the period's.
            [Asked("¿Tienen parqueadero?", ago(days=120)), Asked("¿Hay parqueo?", ago(days=2))],
        )
        nequi = await add_group(
            connection,
            esquina,
            [Asked("¿Aceptan Nequi?", ago(days=3)), Asked("¿Reciben Nequi?", ago(days=1))],
        )
        kids = await add_group(connection, esquina, [Asked("¿Menú infantil?", ago(hours=2))])
        await add_group(connection, esquina, [Asked("¿Tienen wifi?", ago(days=9))])
        await add_group(
            connection,
            esquina,
            [Asked("¿Me pasan la receta?", ago(days=1)), Asked("¿La receta?", ago(days=1))],
            GroupSetup(status="dismissed"),
        )
        await add_group(
            connection,
            esquina,
            [Asked("¿Quién ganó?", ago(days=1), reason="OFF_TOPIC")] * 3,
            GroupSetup(detected_kind="off_topic"),
        )

    uncovered = (await overview(client))["uncovered"]

    assert isinstance(uncovered, list)
    # Two times each: the more recently asked first.
    assert [group["id"] for group in uncovered] == [str(nequi.id), str(parking.id), str(kids.id)]
    assert (uncovered[1]["question"], uncovered[1]["times"]) == ("¿Tienen parqueadero?", 2)


async def test_the_latest_questions_are_the_customers_newest_and_the_kpis_count_the_period(
    client: AsyncClient, db_engine: AsyncEngine, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        for hours in (1, 2, 3, 4, 5, 6):
            await add_question(connection, esquina, ago(hours=hours), channel="widget")
        await add_question(connection, esquina, ago(hours=7), reason="NOT_ANSWERABLE")
        # Newer, but not a customer's.
        await add_question(connection, esquina, ago(hours=0.5), channel="test")
        await add_question(connection, esquina, ago(hours=0.5), channel="demo")

    body = await overview(client)

    latest = body["latest"]
    assert isinstance(latest, list)
    assert [datetime.fromisoformat(item["asked_at"]) for item in latest] == [
        ago(hours=hours) for hours in (1, 2, 3, 4, 5)
    ]
    assert {item["channel"] for item in latest} == {"widget"}
    assert set(latest[0]) == {
        "message_id",
        "conversation_id",
        "channel",
        "question",
        "language",
        "refusal_kind",
        "asked_at",
    }
    assert body["results"] == {"answered": 6, "not_documented": 1, "off_topic": 0}


async def test_another_business_never_shows(
    client: AsyncClient, db_engine: AsyncEngine, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        fogon = await add_business(connection, "user_owner_b")
        await add_question(connection, fogon, ago(hours=1))
        await add_group(connection, fogon, [Asked("¿Tienen parqueadero?", ago(days=1))])
        await set_test_count(connection, fogon, date(2026, 11, 28), 1)
        await connection.execute(
            text(
                "INSERT INTO documents (business_id, file_name, format, source, size_bytes,"
                " status) VALUES (:id, 'carta.pdf', 'pdf', 'upload', 1024, 'ready')"
            ),
            {"id": fogon},
        )

    body = await overview(client)

    assert (body["latest"], body["uncovered"], body["checklist"]) == ([], [], NOTHING_DONE)
    assert body["results"] == {"answered": 0, "not_documented": 0, "off_topic": 0}


async def test_an_unknown_time_zone_is_a_validation_error(
    client: AsyncClient, esquina: UUID
) -> None:
    response = await client.get("/overview", params={"tz": "Mars/Olympus"}, headers=bearer())

    assert response.status_code == 422
    assert response.json()["error"]["params"] == {"fields": ["tz"]}
