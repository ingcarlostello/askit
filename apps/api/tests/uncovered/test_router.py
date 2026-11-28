"""The owner's reads of their uncovered questions (plan, 8.5b1), through the API
as askit_app with Row-Level Security. Groups are seeded as the recorder leaves
them, at known times, and the clock is fixed."""

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.limits.dependencies import get_now
from tests.conftest import bearer
from tests.uncovered.seed import Asked, GroupSetup, add_business, add_faq, add_group

pytestmark = pytest.mark.db

NOW = datetime(2026, 11, 27, 15, 0, tzinfo=UTC)
# The period the web sends for "Last 30 days".
SINCE = {"since": (NOW - timedelta(days=30)).isoformat()}


def ago(*, days: float = 0, hours: float = 0) -> datetime:
    return NOW - timedelta(days=days, hours=hours)


@pytest.fixture(autouse=True)
def clock(app: FastAPI) -> None:
    app.dependency_overrides[get_now] = lambda: NOW


@pytest.fixture
async def esquina(db_engine: AsyncEngine) -> UUID:
    """The signed-in owner's business."""
    async with db_engine.begin() as connection:
        return await add_business(connection, "user_owner_a")


async def test_lists_the_period_s_groups_most_asked_first_with_the_tabs_open_counts(
    client: AsyncClient, db_engine: AsyncEngine, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        parking = await add_group(
            connection,
            esquina,
            [
                # Before the period: it names the group, but isn't counted.
                Asked("¿Tienen parqueadero?", ago(days=40)),
                Asked("¿Hay parqueadero?", ago(days=3)),
                Asked("Is there parking?", ago(days=2), channel="widget", language="en"),
                Asked("¿Dónde parqueo?", ago(hours=5)),
            ],
        )
        nequi = await add_group(connection, esquina, [Asked("¿Aceptan Nequi?", ago(hours=1))])
        # Open in the tab, but asked only before the period.
        await add_group(connection, esquina, [Asked("¿Tienen menú para niños?", ago(days=45))])
        # Another status, and the other list.
        await add_group(
            connection,
            esquina,
            [Asked("¿Me pasan la receta?", ago(days=1))],
            GroupSetup(status="dismissed"),
        )
        await add_group(
            connection,
            esquina,
            [Asked("¿Quién ganó el Mundial?", ago(days=1), reason="OFF_TOPIC")],
            GroupSetup(detected_kind="off_topic"),
        )

    body = (await client.get("/uncovered-questions", params=SINCE, headers=bearer())).json()

    assert (body["has_groups"], body["has_more"]) == (True, False)
    assert body["open_counts"] == {"not_documented": 3, "off_topic": 1}
    assert [group["id"] for group in body["groups"]] == [str(parking.id), str(nequi.id)]
    row = body["groups"][0]
    assert datetime.fromisoformat(row.pop("last_asked_at")) == ago(hours=5)
    row.pop("status_changed_at")
    assert row == {
        "id": str(parking.id),
        "question": "¿Tienen parqueadero?",
        "question_language": "es",
        "times": 3,
        "channels": ["link", "widget"],
        "languages": ["en", "es"],
        "resolved_by": None,
        "is_asked_again": False,
        "is_threshold_only": False,
        "hits_since_resolved": 0,
    }


async def test_each_status_has_its_list_and_the_owner_s_list_wins(
    client: AsyncClient, db_engine: AsyncEngine, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        faq = await add_faq(connection, esquina)
        resolved = await add_group(
            connection,
            esquina,
            [Asked("¿Abren el 24 de diciembre?", ago(days=7))],
            GroupSetup(
                status="resolved",
                resolved_by="faq",
                faq_document_id=faq,
                hits_since_resolved=3,
                status_changed_at=ago(days=6),
            ),
        )
        asked_again = await add_group(
            connection,
            esquina,
            [Asked("¿Tienen opciones veganas?", ago(days=2))],
            GroupSetup(resolved_by="covered"),
        )
        # Only the threshold refused it, and the owner moved it.
        moved = await add_group(
            connection,
            esquina,
            [Asked("¿Cuál es la clave del wifi?", ago(days=1), reason="BELOW_THRESHOLD")],
            GroupSetup(detected_kind="off_topic", owner_kind="not_documented"),
        )
        dinosaurs = await add_group(
            connection,
            esquina,
            [
                Asked("¿Y los dinosaurios?", ago(days=1), reason="BELOW_THRESHOLD"),
                Asked("¿Cuándo se extinguieron?", ago(hours=2), reason="OFF_TOPIC"),
            ],
            GroupSetup(detected_kind="off_topic"),
        )

    resolved_list = (
        await client.get(
            "/uncovered-questions", params=SINCE | {"status": "resolved"}, headers=bearer()
        )
    ).json()["groups"]
    open_list = (await client.get("/uncovered-questions", params=SINCE, headers=bearer())).json()[
        "groups"
    ]
    off_topic = (
        await client.get(
            "/uncovered-questions", params=SINCE | {"kind": "off_topic"}, headers=bearer()
        )
    ).json()["groups"]

    assert [
        (group["id"], group["resolved_by"], group["hits_since_resolved"]) for group in resolved_list
    ] == [(str(resolved.id), "faq", 3)]
    assert datetime.fromisoformat(resolved_list[0]["status_changed_at"]) == ago(days=6)
    assert {
        group["id"]: (group["is_asked_again"], group["is_threshold_only"]) for group in open_list
    } == {str(asked_again.id): (True, False), str(moved.id): (False, True)}
    # The model read one of its questions.
    assert [(group["id"], group["is_threshold_only"]) for group in off_topic] == [
        (str(dinosaurs.id), False)
    ]


async def test_a_list_holds_its_most_asked_groups_and_says_more_matched(
    client: AsyncClient,
    db_engine: AsyncEngine,
    esquina: UUID,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("askit_api.uncovered.service.LIST_MAX_GROUPS", 2)
    async with db_engine.begin() as connection:
        twice = await add_group(
            connection,
            esquina,
            [Asked("¿Tienen parqueadero?", ago(days=2)), Asked("¿Hay parqueadero?", ago(days=1))],
        )
        latest = await add_group(connection, esquina, [Asked("¿Aceptan Nequi?", ago(hours=2))])
        await add_group(connection, esquina, [Asked("¿Tienen menú para niños?", ago(days=3))])

    body = (await client.get("/uncovered-questions", params=SINCE, headers=bearer())).json()

    assert [group["id"] for group in body["groups"]] == [str(twice.id), str(latest.id)]
    assert body["has_more"] is True


async def test_the_map_counts_a_list_s_questions_per_utc_hour_in_every_status(
    client: AsyncClient, db_engine: AsyncEngine, esquina: UUID
) -> None:
    hour = datetime(2026, 11, 26, 10, 0, tzinfo=UTC)
    async with db_engine.begin() as connection:
        await add_group(
            connection,
            esquina,
            [
                Asked("¿Tienen parqueadero?", hour + timedelta(minutes=5)),
                Asked("¿Hay parqueadero?", hour + timedelta(minutes=55)),
                Asked("¿Dónde parqueo?", hour + timedelta(hours=2, minutes=30)),
                # Before the period.
                Asked("¿Parqueadero?", ago(days=30, hours=1)),
            ],
        )
        await add_group(
            connection,
            esquina,
            [Asked("¿Me pasan la receta?", hour + timedelta(minutes=20))],
            GroupSetup(status="dismissed"),
        )
        await add_group(
            connection,
            esquina,
            [Asked("¿Quién ganó el Mundial?", hour, reason="OFF_TOPIC")],
            GroupSetup(detected_kind="off_topic"),
        )

    body = (await client.get("/uncovered-questions/hours", params=SINCE, headers=bearer())).json()

    assert [(datetime.fromisoformat(item["hour"]), item["count"]) for item in body["hours"]] == [
        (hour, 3),
        (hour + timedelta(hours=2), 1),
    ]


@pytest.mark.usefixtures("esquina")
@pytest.mark.parametrize("path", ["/uncovered-questions", "/uncovered-questions/hours"])
@pytest.mark.parametrize(
    "since",
    [
        pytest.param((NOW - timedelta(days=92)).isoformat(), id="too-far-back"),
        pytest.param((NOW + timedelta(minutes=1)).isoformat(), id="after-now"),
        pytest.param("2026-11-20T00:00:00", id="without-a-time-zone"),
    ],
)
async def test_a_period_that_cant_be_one_is_a_validation_error(
    client: AsyncClient, path: str, since: str
) -> None:
    response = await client.get(path, params={"since": since}, headers=bearer())

    assert response.status_code == 422
    assert response.json() == {
        "error": {"code": "VALIDATION_ERROR", "params": {"fields": ["since"]}}
    }


async def test_a_group_s_detail_counts_all_its_questions_with_its_latest_wordings(
    client: AsyncClient,
    db_engine: AsyncEngine,
    esquina: UUID,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("askit_api.uncovered.service.WORDINGS_MAX", 2)
    async with db_engine.begin() as connection:
        parking = await add_group(
            connection,
            esquina,
            [
                Asked("¿Tienen parqueadero?", ago(days=100)),
                Asked("Is there parking?", ago(days=2), channel="widget", language="en"),
                Asked("¿Hay parqueadero?", ago(hours=3), channel="demo"),
            ],
        )

    body = (await client.get(f"/uncovered-questions/{parking.id}", headers=bearer())).json()

    assert (body["question"], body["times"], body["kind"], body["status"], body["faq"]) == (
        "¿Tienen parqueadero?",
        3,
        "not_documented",
        "open",
        None,
    )
    assert (body["channels"], body["languages"]) == (["demo", "link", "widget"], ["en", "es"])
    assert datetime.fromisoformat(body["last_asked_at"]) == ago(hours=3)
    assert [
        (
            wording["question"],
            wording["channel"],
            wording["language"],
            datetime.fromisoformat(wording["asked_at"]),
            wording["message_id"],
            wording["conversation_id"],
        )
        for wording in body["wordings"]
    ] == [
        (
            "¿Hay parqueadero?",
            "demo",
            "es",
            ago(hours=3),
            str(parking.message_ids[2]),
            str(parking.conversation_ids[2]),
        ),
        (
            "Is there parking?",
            "widget",
            "en",
            ago(days=2),
            str(parking.message_ids[1]),
            str(parking.conversation_ids[1]),
        ),
    ]


async def test_a_group_s_detail_shows_its_faq_until_the_owner_deletes_it(
    client: AsyncClient, db_engine: AsyncEngine, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        faq = await add_faq(connection, esquina)
        group = await add_group(
            connection,
            esquina,
            [Asked("¿Tienen parqueadero?", ago(days=2))],
            GroupSetup(status="resolved", resolved_by="faq", faq_document_id=faq),
        )

    shown = (await client.get(f"/uncovered-questions/{group.id}", headers=bearer())).json()
    async with db_engine.begin() as connection:
        await connection.execute(text("DELETE FROM documents WHERE id = :id"), {"id": faq})
    deleted = (await client.get(f"/uncovered-questions/{group.id}", headers=bearer())).json()

    assert shown["faq"] == {
        "id": str(faq),
        "file_name": "FAQ · ¿Tienen parqueadero?",
        "status": "ready",
        "error_code": None,
        "chunk_count": 1,
    }
    assert (deleted["status"], deleted["resolved_by"], deleted["faq"]) == ("resolved", "faq", None)


async def test_reading_a_group_queues_again_an_faq_whose_run_was_lost(
    client: AsyncClient, db_engine: AsyncEngine, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        group = await add_group(connection, esquina, [Asked("¿Tienen parqueadero?", ago(days=1))])
    answered = await client.post(
        f"/uncovered-questions/{group.id}/answer",
        json={"question": "¿Tienen parqueadero?", "answer": "Hay uno público a media cuadra."},
        headers=bearer(),
    )
    faq_id = answered.json()["faq"]["id"]
    # A restart in the middle of its processing: a run that started an hour ago
    # and never finished.
    async with db_engine.begin() as connection:
        await connection.execute(text("DELETE FROM chunks WHERE document_id = :id"), {"id": faq_id})
        await connection.execute(
            text(
                "UPDATE documents SET status = 'processing', chunk_count = 0,"
                " processing_attempts = 1,"
                " processing_started_at = now() - interval '1 hour' WHERE id = :id"
            ),
            {"id": faq_id},
        )

    queued = (await client.get(f"/uncovered-questions/{group.id}", headers=bearer())).json()
    processed = (await client.get(f"/uncovered-questions/{group.id}", headers=bearer())).json()

    assert queued["faq"]["status"] == "pending"
    assert (processed["faq"]["status"], processed["faq"]["chunk_count"]) == ("ready", 1)


async def test_another_business_groups_are_never_listed_counted_or_found(
    client: AsyncClient, db_engine: AsyncEngine, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        fogon = await add_business(connection, "user_owner_b")
        theirs = await add_group(connection, fogon, [Asked("¿Tienen parqueadero?", ago(days=1))])

    listed = (await client.get("/uncovered-questions", params=SINCE, headers=bearer())).json()
    hours = (await client.get("/uncovered-questions/hours", params=SINCE, headers=bearer())).json()
    found = await client.get(f"/uncovered-questions/{theirs.id}", headers=bearer())
    unknown = await client.get(f"/uncovered-questions/{uuid4()}", headers=bearer())

    assert listed == {
        "has_groups": False,
        "open_counts": {"not_documented": 0, "off_topic": 0},
        "groups": [],
        "has_more": False,
    }
    assert hours == {"hours": []}
    assert found.status_code == unknown.status_code == 404
    assert found.json() == {"error": {"code": "UNCOVERED_GROUP_NOT_FOUND", "params": {}}}
