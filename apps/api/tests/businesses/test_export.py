"""The export's ZIP (plan, 8.4d2; Ley 1581): everything Askit keeps of an
account and its business, as the owner role, as its script runs it."""

import csv
import io
import zipfile
from datetime import UTC, date, datetime

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.businesses.export import export_owner_data, safe_cell
from askit_api.core.db import create_session_factory
from askit_api.documents.helpers import storage_key
from tests.assistant.seed import seed_settings
from tests.billing.seed import seed_checkout, seed_subscription
from tests.conftest import InMemoryStorage
from tests.conversations.seed import seed_conversation
from tests.suggestions.seed import seed_document

OWNER = "user_asking"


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
        (True, "True"),
        (datetime(2026, 11, 24, 12, 0, tzinfo=UTC), "2026-11-24T12:00:00+00:00"),
        (date(2026, 11, 24), "2026-11-24"),
        ({"page": 2}, '{"page": 2}'),
    ],
)
def test_a_cell_never_runs_as_a_formula(value: object, cell: str) -> None:
    assert safe_cell(value) == cell


def rows(archive: zipfile.ZipFile, name: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(archive.read(name).decode("utf-8-sig"))))


async def export(db_engine: AsyncEngine, storage: InMemoryStorage) -> zipfile.ZipFile:
    async with create_session_factory(db_engine)() as session:
        data = await export_owner_data(session, storage, OWNER)
    return zipfile.ZipFile(io.BytesIO(data))


@pytest.mark.db
async def test_exports_the_account_and_its_business_with_its_originals(
    db_engine: AsyncEngine, storage: InMemoryStorage
) -> None:
    async with db_engine.begin() as connection:
        seeded = await seed_conversation(connection, OWNER, channel="link")
        business_id = seeded.business_id
        await seed_settings(connection, business_id, "La Esquina")
        document_id = await seed_document(connection, business_id, "carta.md", ["Risotto"])
        await seed_checkout(connection, OWNER, datetime(2026, 11, 1, tzinfo=UTC))
        await connection.execute(
            text("UPDATE accounts SET email = 'ana@example.com' WHERE user_id = :owner"),
            {"owner": OWNER},
        )
        await seed_subscription(connection, OWNER)
        await connection.execute(
            text("INSERT INTO demo_question_counts VALUES (:owner, '2026-11-20', 4)"),
            {"owner": OWNER},
        )
        # A visitor's question that a spreadsheet would run.
        await connection.execute(text("UPDATE messages SET question = '=1+1'"))
    storage.objects[storage_key(business_id, document_id)] = b"# Carta\nRisotto"

    archive = await export(db_engine, storage)

    assert sorted(archive.namelist()) == sorted(
        [
            "README.txt",
            "account.csv",
            "subscriptions.csv",
            "demo_questions.csv",
            "business.csv",
            "assistant.csv",
            "channels.csv",
            "documents.csv",
            f"originals/{document_id}-carta.md",
            "passages.csv",
            "conversations.csv",
        ]
    )
    assert rows(archive, "account.csv")[1][:3] == [OWNER, "ana@example.com", ""]
    assert rows(archive, "subscriptions.csv")[1][1] == "active"
    assert rows(archive, "demo_questions.csv")[1:] == [["2026-11-20", "4"]]
    assert rows(archive, "assistant.csv")[1][0] == "La Esquina"
    assert archive.read(f"originals/{document_id}-carta.md") == b"# Carta\nRisotto"
    # The passage's text, never its vector.
    assert rows(archive, "passages.csv")[0] == [
        "document_id",
        "position",
        "source",
        "location",
        "text",
    ]
    assert rows(archive, "passages.csv")[1][4] == "Risotto"
    [conversation] = rows(archive, "conversations.csv")[1:]
    assert (conversation[1], conversation[4]) == ("link", "'=1+1")


@pytest.mark.db
async def test_an_account_without_a_business_exports_its_account_only(
    db_engine: AsyncEngine, storage: InMemoryStorage
) -> None:
    async with db_engine.begin() as connection:
        await seed_checkout(connection, OWNER, datetime(2026, 11, 1, tzinfo=UTC))

    archive = await export(db_engine, storage)

    assert sorted(archive.namelist()) == [
        "README.txt",
        "account.csv",
        "demo_questions.csv",
        "subscriptions.csv",
    ]
