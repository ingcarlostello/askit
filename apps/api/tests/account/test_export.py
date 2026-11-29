"""Account's export (plan, 8.7d; Ley 1581): everything Askit keeps of an
account and its business, in the person's language. Read as askit_app through
each package's service, so Row-Level Security shows only its own business. And
GET /account/export, at most 5 an hour per account."""

import csv
import io
import zipfile
from datetime import UTC, date, datetime, timedelta
from uuid import UUID

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.account.export import safe_cell
from askit_api.account.export_texts import EXPORT_TEXTS
from askit_api.account.service import ExportSources, export_account
from askit_api.assistant.service import AssistantService
from askit_api.billing.service import BillingRules, BillingService
from askit_api.businesses.service import BusinessService
from askit_api.conversations.service import ConversationsService
from askit_api.core.i18n import Locale
from askit_api.documents.helpers import storage_key
from askit_api.documents.service import DocumentsService
from askit_api.limits.dependencies import get_now
from askit_api.uncovered.service import UncoveredService
from askit_api.widget.service import WidgetService
from tests.assistant.seed import seed_settings
from tests.billing.seed import seed_checkout, seed_subscription
from tests.conftest import InMemoryStorage, bearer, make_settings
from tests.suggestions.seed import seed_document
from tests.uncovered.seed import Asked, add_business, add_chat, add_group

type Sessions = async_sessionmaker[AsyncSession]

# Comp (DASHBOARD_OWNER_IDS), so Account lets it in.
OWNER = "user_owner_a"
NOW = datetime(2026, 11, 29, 14, 5, tzinfo=UTC)
ES = EXPORT_TEXTS["es"]
EN = EXPORT_TEXTS["en"]
URL = "/account/export"


@pytest.mark.parametrize(
    ("value", "cell"),
    [
        ('=HYPERLINK("http://x")', '\'=HYPERLINK("http://x")'),
        ("+57 300 000 0000", "'+57 300 000 0000"),
        ("-1+1", "'-1+1"),
        ("@SUM(A1)", "'@SUM(A1)"),
        ("¿Abren el domingo?", "¿Abren el domingo?"),
        (-5, "-5"),
        (None, ""),
        (True, "sí"),
        (False, "no"),
        (datetime(2026, 11, 24, 12, 0, tzinfo=UTC), "2026-11-24T12:00:00+00:00"),
        (date(2026, 11, 24), "2026-11-24"),
        ({"page": 2}, '{"page": 2}'),
    ],
)
def test_a_cell_never_runs_as_a_formula_and_says_yes_or_no_in_the_language(
    value: object, cell: str
) -> None:
    assert safe_cell(value, ES) == cell


def sources_for(session: AsyncSession, storage: InMemoryStorage) -> ExportSources:
    documents = DocumentsService(session, storage, 10 * 1024 * 1024)
    assistant = AssistantService(session)
    return ExportSources(
        session=session,
        billing=BillingService(session, BillingRules.from_settings(make_settings())),
        businesses=BusinessService(session),
        assistant=assistant,
        widget=WidgetService(session, assistant=assistant, allow_local_origins=False),
        documents=documents,
        conversations=ConversationsService(session),
        uncovered=UncoveredService(session, documents),
    )


async def export(
    app_sessions: Sessions, storage: InMemoryStorage, locale: Locale = "es"
) -> zipfile.ZipFile:
    async with app_sessions() as session:
        result = await export_account(sources_for(session, storage), OWNER, locale, NOW)
    return zipfile.ZipFile(io.BytesIO(result.data))


def rows(archive: zipfile.ZipFile, name: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(archive.read(name).decode("utf-8-sig"))))


async def seed_account(db_engine: AsyncEngine) -> None:
    async with db_engine.begin() as connection:
        await seed_checkout(connection, OWNER, NOW - timedelta(days=20))
        await connection.execute(
            text(
                "UPDATE accounts SET email = 'ana@example.com', time_zone = 'America/Bogota'"
                " WHERE user_id = :owner"
            ),
            {"owner": OWNER},
        )
        await seed_subscription(connection, OWNER)
        await connection.execute(
            text("INSERT INTO demo_question_counts VALUES (:owner, '2026-11-20', 4)"),
            {"owner": OWNER},
        )


@pytest.fixture
async def seeded(db_engine: AsyncEngine, storage: InMemoryStorage) -> tuple[UUID, UUID, UUID]:
    """The owner's account with its plan and demo counts, and its business: its
    settings, a document with its original, a link question a spreadsheet would
    run, an answered test, and an uncovered group. Another business's rows,
    which never show."""
    await seed_account(db_engine)
    async with db_engine.begin() as connection:
        business_id = await add_business(connection, OWNER)
        await seed_settings(connection, business_id, "La Esquina")
        document_id = await seed_document(connection, business_id, "carta.md", ["Risotto"])
        await add_chat(connection, business_id, ["=1+1"], channel="link")
        await add_chat(
            connection, business_id, ["¿Tienen terraza?"], channel="test", answerable=True
        )
        group = await add_group(
            connection, business_id, [Asked("¿Hay parqueadero?", NOW - timedelta(days=1))]
        )
        other = await add_business(connection, "user_owner_b")
        await add_chat(connection, other, ["Pregunta de otro negocio"])
        other_document = await seed_document(connection, other, "otro.md", ["Otro"])
    storage.objects[storage_key(business_id, document_id)] = b"# Carta\nRisotto"
    storage.objects[storage_key(other, other_document)] = b"# Otro"
    return business_id, document_id, group.id


@pytest.mark.db
async def test_exports_the_account_and_only_its_own_business_in_spanish(
    app_sessions: Sessions, storage: InMemoryStorage, seeded: tuple[UUID, UUID, UUID]
) -> None:
    business_id, document_id, group_id = seeded

    archive = await export(app_sessions, storage)

    assert sorted(archive.namelist()) == sorted(
        [
            "README.txt",
            "cuenta.csv",
            "suscripciones.csv",
            "demo.csv",
            "negocio.csv",
            "asistente.csv",
            "canales.csv",
            "documentos.csv",
            f"originales/{document_id}-carta.md",
            "fragmentos.csv",
            "conversaciones.csv",
            "sin_responder.csv",
        ]
    )
    readme = archive.read("README.txt").decode()
    assert "tal como\nestaba el 2026-11-29 14:05 (UTC)" in readme
    assert "Escríbenos a hola@askit.site." in readme
    [header, account] = rows(archive, "cuenta.csv")
    assert header == list(ES.files["account"].columns)
    assert account[:6] == [OWNER, "ana@example.com", "", "America/Bogota", "light", "none"]
    assert rows(archive, "suscripciones.csv")[1][1] == "active"
    assert rows(archive, "demo.csv")[1:] == [["2026-11-20", "4"]]
    assert rows(archive, "negocio.csv")[1][0] == str(business_id)
    assert rows(archive, "asistente.csv")[1][0] == "La Esquina"
    # The link is off until the owner turns it on.
    assert rows(archive, "canales.csv")[1][0] == "no"
    assert archive.read(f"originales/{document_id}-carta.md") == b"# Carta\nRisotto"
    # The passage's text, never its vector.
    assert rows(archive, "fragmentos.csv")[1][4] == "Risotto"
    conversations = rows(archive, "conversaciones.csv")[1:]
    assert sorted((row[1], row[5], row[7]) for row in conversations) == [
        ("link", "'=1+1", "not_documented"),
        ("link", "¿Hay parqueadero?", "not_documented"),
        ("test", "¿Tienen terraza?", "answered"),
    ]
    assert rows(archive, "sin_responder.csv")[1:] == [
        [
            str(group_id),
            "not_documented",
            "open",
            (NOW - timedelta(days=1)).isoformat(),
            "link",
            "es",
            "¿Hay parqueadero?",
        ]
    ]
    everything = b"".join(archive.read(name) for name in archive.namelist())
    assert b"Pregunta de otro negocio" not in everything
    assert b"# Otro" not in everything


@pytest.mark.db
async def test_names_the_files_and_their_columns_in_english(
    app_sessions: Sessions, storage: InMemoryStorage, seeded: tuple[UUID, UUID, UUID]
) -> None:
    _, document_id, _ = seeded

    archive = await export(app_sessions, storage, "en")

    names = archive.namelist()
    assert {"account.csv", "conversations.csv", "uncovered.csv", "passages.csv"} <= set(names)
    assert f"originals/{document_id}-carta.md" in names
    assert rows(archive, "conversations.csv")[0] == list(EN.files["conversations"].columns)
    assert "as it was\non 2026-11-29 14:05 (UTC)" in archive.read("README.txt").decode()


@pytest.mark.db
async def test_an_account_without_a_business_exports_its_account_only(
    app_sessions: Sessions, db_engine: AsyncEngine, storage: InMemoryStorage
) -> None:
    await seed_account(db_engine)

    archive = await export(app_sessions, storage)

    assert sorted(archive.namelist()) == [
        "README.txt",
        "cuenta.csv",
        "demo.csv",
        "suscripciones.csv",
    ]


@pytest.fixture
def clock(app: FastAPI) -> None:
    app.dependency_overrides[get_now] = lambda: NOW


@pytest.mark.db
@pytest.mark.usefixtures("clock")
async def test_downloads_the_zip_named_in_its_language(
    client: AsyncClient, seeded: tuple[UUID, UUID, UUID]
) -> None:
    response = await client.get(URL, params={"locale": "es"}, headers=bearer(OWNER))

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/zip"
    assert response.headers["content-disposition"] == (
        'attachment; filename="askit-datos-2026-11-29.zip"'
    )
    assert "conversaciones.csv" in zipfile.ZipFile(io.BytesIO(response.content)).namelist()


@pytest.mark.db
@pytest.mark.usefixtures("clock")
async def test_a_sixth_download_in_an_hour_waits_for_the_first_to_leave_it(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    for _ in range(5):
        assert (
            await client.get(URL, params={"locale": "es"}, headers=bearer(OWNER))
        ).status_code == 200

    response = await client.get(URL, params={"locale": "es"}, headers=bearer(OWNER))

    assert response.status_code == 429
    assert response.json() == {
        "error": {"code": "RATE_LIMITED", "params": {"retry_after_seconds": 3600}}
    }
    assert response.headers["retry-after"] == "3600"


@pytest.mark.db
async def test_needs_the_language(client: AsyncClient, db_engine: AsyncEngine) -> None:
    response = await client.get(URL, headers=bearer(OWNER))

    assert response.status_code == 422


@pytest.mark.db
async def test_an_account_without_a_dashboard_downloads_nothing(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    response = await client.get(URL, params={"locale": "es"}, headers=bearer("user_demo_only"))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "DASHBOARD_NOT_AVAILABLE"
