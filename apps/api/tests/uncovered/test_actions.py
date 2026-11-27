"""What the owner does with an uncovered group (plan, 8.5b2), through the API as
askit_app with Row-Level Security: "Answer it" with its FAQ, and the state
changes."""

from dataclasses import replace
from datetime import UTC, datetime
from uuid import UUID

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.core.db import bind_business
from askit_api.documents.constants import BYTES_PER_MB
from askit_api.documents.helpers import storage_key
from askit_api.documents.service import DocumentsService
from askit_api.uncovered.service import UncoveredService
from tests.conftest import TEST_STORAGE_MB, InMemoryStorage, bearer
from tests.uncovered.seed import Asked, GroupSetup, SeededGroup, add_business, add_group

pytestmark = pytest.mark.db

type Sessions = async_sessionmaker[AsyncSession]

ASKED = [Asked("¿Tienen parqueadero?", datetime(2026, 11, 26, 19, 58, tzinfo=UTC))]
ANSWER = {
    "question": "¿Tienen parqueadero?",
    "answer": "No tenemos parqueadero propio. Hay uno público a media cuadra.",
}
CHANGED_BEFORE = datetime(2026, 11, 1, tzinfo=UTC)


async def rows(db_engine: AsyncEngine, query: str) -> list[tuple[object, ...]]:
    async with db_engine.connect() as connection:
        return [tuple(row) for row in await connection.execute(text(query))]


@pytest.fixture
async def esquina(db_engine: AsyncEngine) -> UUID:
    """The signed-in owner's business."""
    async with db_engine.begin() as connection:
        return await add_business(connection, "user_owner_a")


@pytest.fixture
async def parking(db_engine: AsyncEngine, esquina: UUID) -> SeededGroup:
    """An open group of one refused question."""
    async with db_engine.begin() as connection:
        return await add_group(connection, esquina, ASKED)


async def test_answer_it_saves_an_faq_that_resolves_the_group_and_is_processed(
    client: AsyncClient,
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    esquina: UUID,
    parking: SeededGroup,
) -> None:
    response = await client.post(
        f"/uncovered-questions/{parking.id}/answer", json=ANSWER, headers=bearer()
    )

    assert response.status_code == 200
    body = response.json()
    assert (body["status"], body["resolved_by"], body["hits_since_resolved"]) == (
        "resolved",
        "faq",
        0,
    )
    faq = body["faq"]
    assert (faq["file_name"], faq["status"]) == ("FAQ · ¿Tienen parqueadero?", "pending")
    # Markdown, with the question as its heading.
    assert storage.objects == {
        storage_key(esquina, UUID(faq["id"])): (
            "# ¿Tienen parqueadero?\n\n"
            "No tenemos parqueadero propio. Hay uno público a media cuadra.\n"
        ).encode()
    }
    # Processed after the response, like any pasted text.
    assert await rows(db_engine, "SELECT source, status, chunk_count FROM documents") == [
        ("paste", "ready", 1)
    ]


async def test_answer_it_with_the_storage_full_leaves_the_group_open(
    client: AsyncClient,
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    esquina: UUID,
    parking: SeededGroup,
) -> None:
    async with db_engine.begin() as connection:
        await connection.execute(
            text(
                "INSERT INTO documents (business_id, file_name, format, source, size_bytes,"
                " status, chunk_count) VALUES (:id, 'carta.pdf', 'pdf', 'upload', :size,"
                " 'ready', 0)"
            ),
            {"id": esquina, "size": TEST_STORAGE_MB * BYTES_PER_MB},
        )

    response = await client.post(
        f"/uncovered-questions/{parking.id}/answer", json=ANSWER, headers=bearer()
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "STORAGE_LIMIT_REACHED"
    assert await rows(db_engine, "SELECT status, resolved_by FROM uncovered_groups") == [
        ("open", None)
    ]
    assert await rows(db_engine, "SELECT count(*) FROM documents") == [(1,)]
    assert storage.objects == {}


async def test_answer_it_that_fails_to_commit_leaves_the_group_open_and_no_original_in_r2(
    app_sessions: Sessions,
    db_engine: AsyncEngine,
    esquina: UUID,
    parking: SeededGroup,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    storage = InMemoryStorage()

    async def lost() -> None:
        raise ConnectionError("the database went away")

    async with app_sessions() as session:
        await bind_business(session, esquina)
        service = UncoveredService(session, DocumentsService(session, storage, BYTES_PER_MB))
        monkeypatch.setattr(session, "commit", lost)
        with pytest.raises(ConnectionError):
            await service.answer(
                esquina, parking.id, question=ANSWER["question"], answer=ANSWER["answer"]
            )

    assert storage.objects == {}
    assert await rows(db_engine, "SELECT status, faq_document_id FROM uncovered_groups") == [
        ("open", None)
    ]
    assert await rows(db_engine, "SELECT count(*) FROM documents") == [(0,)]


async def test_answer_it_answers_only_an_open_group(
    client: AsyncClient, db_engine: AsyncEngine, storage: InMemoryStorage, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        group = await add_group(connection, esquina, ASKED, GroupSetup(status="dismissed"))

    response = await client.post(
        f"/uncovered-questions/{group.id}/answer", json=ANSWER, headers=bearer()
    )

    assert response.status_code == 409
    assert response.json() == {"error": {"code": "UNCOVERED_GROUP_CHANGED", "params": {}}}
    assert await rows(db_engine, "SELECT count(*) FROM documents") == [(0,)]
    assert storage.objects == {}


@pytest.mark.parametrize(
    ("body", "field"),
    [
        pytest.param(ANSWER | {"answer": "   "}, "answer", id="no-answer"),
        pytest.param(ANSWER | {"answer": "a" * 10_001}, "answer", id="too-long"),
        pytest.param(ANSWER | {"question": "¿Tienen\nparqueadero?"}, "question", id="two-lines"),
    ],
)
async def test_answer_it_needs_a_question_on_one_line_and_an_answer(
    client: AsyncClient, parking: SeededGroup, body: dict[str, str], field: str
) -> None:
    response = await client.post(
        f"/uncovered-questions/{parking.id}/answer", json=body, headers=bearer()
    )

    assert response.status_code == 422
    assert response.json() == {"error": {"code": "VALIDATION_ERROR", "params": {"fields": [field]}}}


@pytest.mark.parametrize(
    ("setup", "change", "expected"),
    [
        pytest.param(
            GroupSetup(), {"action": "dismiss"}, ("dismissed", "not_documented", None), id="dismiss"
        ),
        pytest.param(
            GroupSetup(status="dismissed", resolved_by="covered"),
            {"action": "restore"},
            ("open", "not_documented", None),
            id="restore",
        ),
        pytest.param(
            GroupSetup(), {"action": "cover"}, ("resolved", "not_documented", "covered"), id="cover"
        ),
        pytest.param(
            GroupSetup(status="resolved", resolved_by="answer", hits_since_resolved=2),
            {"action": "reopen"},
            ("open", "not_documented", None),
            id="reopen",
        ),
        pytest.param(
            GroupSetup(),
            {"action": "move", "kind": "off_topic"},
            ("open", "off_topic", None),
            id="move",
        ),
    ],
)
async def test_the_owner_changes_a_group_state(
    client: AsyncClient,
    db_engine: AsyncEngine,
    esquina: UUID,
    setup: GroupSetup,
    change: dict[str, str],
    expected: tuple[str, str, str | None],
) -> None:
    async with db_engine.begin() as connection:
        group = await add_group(
            connection, esquina, ASKED, replace(setup, status_changed_at=CHANGED_BEFORE)
        )

    response = await client.post(
        f"/uncovered-questions/{group.id}/state", json=change, headers=bearer()
    )

    assert response.status_code == 200
    body = response.json()
    assert (body["status"], body["kind"], body["resolved_by"]) == expected
    assert (body["hits_since_resolved"], body["is_asked_again"]) == (0, False)
    # A new status gets its time; moving keeps it.
    is_status_changed = expected[0] != setup.status
    assert (datetime.fromisoformat(body["status_changed_at"]) != CHANGED_BEFORE) is (
        is_status_changed
    )


async def test_the_same_action_twice_changes_nothing_and_a_stale_one_is_a_conflict(
    client: AsyncClient, parking: SeededGroup
) -> None:
    path = f"/uncovered-questions/{parking.id}/state"

    first = await client.post(path, json={"action": "dismiss"}, headers=bearer())
    again = await client.post(path, json={"action": "dismiss"}, headers=bearer())
    # Seen as open in another tab, then marked as covered.
    stale = await client.post(path, json={"action": "cover"}, headers=bearer())

    assert first.status_code == again.status_code == 200
    assert again.json() == first.json()
    assert stale.status_code == 409
    assert stale.json()["error"]["code"] == "UNCOVERED_GROUP_CHANGED"


@pytest.mark.parametrize(
    "change",
    [
        pytest.param({"action": "move"}, id="move-without-a-list"),
        pytest.param({"action": "dismiss", "kind": "off_topic"}, id="a-list-without-move"),
        pytest.param({"action": "delete"}, id="no-such-action"),
    ],
)
async def test_a_state_change_that_isnt_one_is_a_validation_error(
    client: AsyncClient, parking: SeededGroup, change: dict[str, str]
) -> None:
    response = await client.post(
        f"/uncovered-questions/{parking.id}/state", json=change, headers=bearer()
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


async def test_another_business_group_can_t_be_answered_or_changed(
    client: AsyncClient, db_engine: AsyncEngine, storage: InMemoryStorage, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        fogon = await add_business(connection, "user_owner_b")
        theirs = await add_group(connection, fogon, ASKED)

    answered = await client.post(
        f"/uncovered-questions/{theirs.id}/answer", json=ANSWER, headers=bearer()
    )
    changed = await client.post(
        f"/uncovered-questions/{theirs.id}/state", json={"action": "dismiss"}, headers=bearer()
    )

    assert answered.status_code == changed.status_code == 404
    assert changed.json()["error"]["code"] == "UNCOVERED_GROUP_NOT_FOUND"
    assert await rows(db_engine, "SELECT status FROM uncovered_groups") == [("open",)]
    assert storage.objects == {}
