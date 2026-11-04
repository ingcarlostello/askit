from uuid import UUID

import pytest
from httpx import AsyncClient, Response
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.documents.constants import BYTES_PER_MB
from askit_api.documents.helpers import storage_key
from tests.conftest import TEST_STORAGE_MB, InMemoryStorage, bearer
from tests.ingestion.builders import make_docx, make_pdf

PDF = make_pdf([["Carta de primavera", "Paella 18 USD"]])
LIMIT = TEST_STORAGE_MB * BYTES_PER_MB


async def upload(
    client: AsyncClient, name: str, data: bytes, owner: str = "user_owner_a"
) -> Response:
    return await client.post("/documents", files={"file": (name, data)}, headers=bearer(owner))


async def my_business_id(client: AsyncClient, owner: str = "user_owner_a") -> UUID:
    response = await client.get("/businesses/me", headers=bearer(owner))
    return UUID(response.json()["id"])


async def test_rejects_a_request_without_a_session_token(client: AsyncClient) -> None:
    response = await client.get("/documents")

    assert response.status_code == 401


async def test_rejects_a_request_larger_than_any_upload(client: AsyncClient) -> None:
    response = await client.post("/documents", content=b"x" * (LIMIT + 70 * 1024), headers=bearer())

    assert response.status_code == 413
    assert response.json()["error"]["code"] == "REQUEST_TOO_LARGE"


@pytest.mark.db
async def test_uploads_a_document_as_pending_and_keeps_the_original(
    client: AsyncClient, db_engine: AsyncEngine, storage: InMemoryStorage
) -> None:
    response = await upload(client, "C:\\fakepath\\Carta Primavera.pdf", PDF)

    assert response.status_code == 201
    document = response.json()
    assert document["file_name"] == "Carta Primavera.pdf"
    assert (document["format"], document["source"], document["status"]) == (
        "pdf",
        "upload",
        "pending",
    )
    assert document["size_bytes"] == len(PDF)
    key = storage_key(await my_business_id(client), UUID(document["id"]))
    assert storage.objects == {key: PDF}


@pytest.mark.db
async def test_lists_documents_newest_first_with_the_storage_used(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    await upload(client, "carta.pdf", PDF)
    await upload(client, "horarios.md", b"# Horarios\nDe 12 a 23.")

    response = await client.get("/documents", headers=bearer())

    body = response.json()
    assert [document["file_name"] for document in body["documents"]] == [
        "horarios.md",
        "carta.pdf",
    ]
    assert body["storage_used_bytes"] == len(PDF) + len(b"# Horarios\nDe 12 a 23.")
    assert body["storage_limit_bytes"] == LIMIT


@pytest.mark.db
@pytest.mark.parametrize(
    ("name", "data", "code"),
    [
        ("carta-antigua.doc", b"anything", "UNSUPPORTED_FORMAT"),
        ("carta.pdf", make_docx(), "CONTENT_MISMATCH"),
        ("vacio.txt", b"", "EMPTY_FILE"),
        ("..", b"text", "INVALID_FILE_NAME"),
    ],
)
async def test_rejects_an_invalid_file_and_stores_nothing(
    client: AsyncClient,
    db_engine: AsyncEngine,
    storage: InMemoryStorage,
    name: str,
    data: bytes,
    code: str,
) -> None:
    response = await upload(client, name, data)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == code
    assert storage.objects == {}
    async with db_engine.connect() as connection:
        assert (await connection.execute(text("SELECT count(*) FROM documents"))).scalar() == 0


@pytest.mark.db
async def test_rejects_an_upload_beyond_the_storage_limit(
    client: AsyncClient, db_engine: AsyncEngine, storage: InMemoryStorage
) -> None:
    first = await upload(client, "notas.txt", b"a" * (LIMIT - 100))

    second = await upload(client, "mas-notas.txt", b"b" * 101)

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["error"] == {
        "code": "STORAGE_LIMIT_REACHED",
        "params": {"used_bytes": LIMIT - 100, "limit_bytes": LIMIT},
    }
    assert len(storage.objects) == 1


@pytest.mark.db
async def test_pastes_a_text_as_a_markdown_document(
    client: AsyncClient, db_engine: AsyncEngine, storage: InMemoryStorage
) -> None:
    response = await client.post(
        "/documents/text",
        json={"title": "  Preguntas frecuentes ", "text": "# ¿Tienen terraza?\nSí."},
        headers=bearer(),
    )

    assert response.status_code == 201
    document = response.json()
    assert (document["file_name"], document["format"], document["source"]) == (
        "Preguntas frecuentes",
        "md",
        "paste",
    )
    assert list(storage.objects.values()) == ["# ¿Tienen terraza?\nSí.".encode()]


@pytest.mark.db
async def test_replacing_a_document_drops_its_chunks_and_makes_it_pending_again(
    client: AsyncClient, db_engine: AsyncEngine, storage: InMemoryStorage
) -> None:
    document_id = (await upload(client, "carta.pdf", PDF)).json()["id"]
    async with db_engine.begin() as connection:
        await connection.execute(
            text("UPDATE documents SET status = 'ready', chunk_count = 1 WHERE id = :id"),
            {"id": document_id},
        )
    new_version = b"Plato;Precio\nPaella;19 USD\n"

    response = await client.put(
        f"/documents/{document_id}/file",
        files={"file": ("precios.csv", new_version)},
        headers=bearer(),
    )

    assert response.status_code == 200
    document = response.json()
    assert (document["id"], document["file_name"], document["format"]) == (
        document_id,
        "precios.csv",
        "csv",
    )
    assert (document["status"], document["chunk_count"], document["size_bytes"]) == (
        "pending",
        0,
        len(new_version),
    )
    assert list(storage.objects.values()) == [new_version]


@pytest.mark.db
async def test_deletes_a_document_and_its_original(
    client: AsyncClient, db_engine: AsyncEngine, storage: InMemoryStorage
) -> None:
    document_id = (await upload(client, "carta.pdf", PDF)).json()["id"]

    response = await client.delete(f"/documents/{document_id}", headers=bearer())

    assert response.status_code == 204
    assert storage.objects == {}
    async with db_engine.connect() as connection:
        assert (await connection.execute(text("SELECT count(*) FROM documents"))).scalar() == 0


@pytest.mark.db
async def test_an_owner_cannot_see_or_touch_another_owner_documents(
    client: AsyncClient, db_engine: AsyncEngine, storage: InMemoryStorage
) -> None:
    document_id = (await upload(client, "carta.pdf", PDF, owner="user_owner_a")).json()["id"]
    intruder = bearer("user_owner_b")

    listed = await client.get("/documents", headers=intruder)
    deleted = await client.delete(f"/documents/{document_id}", headers=intruder)
    replaced = await client.put(
        f"/documents/{document_id}/file", files={"file": ("x.txt", b"x")}, headers=intruder
    )

    assert listed.json()["documents"] == []
    assert deleted.status_code == replaced.status_code == 404
    assert deleted.json()["error"]["code"] == "DOCUMENT_NOT_FOUND"
    assert list(storage.objects.values()) == [PDF]
