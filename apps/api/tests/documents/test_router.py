from uuid import UUID

import pytest
from httpx import AsyncClient, Response
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from askit_api.documents.constants import BYTES_PER_MB, MAX_PROCESSING_ATTEMPTS
from askit_api.documents.helpers import storage_key
from askit_api.embeddings.base import EmbeddingError
from tests.conftest import TEST_STORAGE_MB, FakeEmbeddings, InMemoryStorage, bearer
from tests.ingestion.builders import make_docx, make_pdf

PDF = make_pdf([["Carta de primavera", "Paella 18 USD"]])
MARKDOWN = b"# Horarios\nDe 12 a 23."
LIMIT = TEST_STORAGE_MB * BYTES_PER_MB


async def upload(
    client: AsyncClient, name: str, data: bytes, owner: str = "user_owner_a"
) -> Response:
    return await client.post("/documents", files={"file": (name, data)}, headers=bearer(owner))


async def my_business_id(client: AsyncClient, owner: str = "user_owner_a") -> UUID:
    response = await client.get("/businesses/me", headers=bearer(owner))
    return UUID(response.json()["id"])


async def statuses(
    client: AsyncClient, owner: str = "user_owner_a"
) -> list[tuple[str, str | None, int]]:
    response = await client.get("/documents", headers=bearer(owner))
    return [
        (document["status"], document["error_code"], document["chunk_count"])
        for document in response.json()["documents"]
    ]


async def lose_the_run(db_engine: AsyncEngine, document_id: str, *, attempts: int = 1) -> None:
    """Leaves the document as a restart in the middle of processing would: a
    run that started an hour ago and never finished."""
    async with db_engine.begin() as connection:
        await connection.execute(
            text("DELETE FROM chunks WHERE document_id = :id"), {"id": document_id}
        )
        await connection.execute(
            text(
                "UPDATE documents SET status = 'processing', chunk_count = 0,"
                " processing_attempts = :attempts,"
                " processing_started_at = now() - interval '1 hour' WHERE id = :id"
            ),
            {"id": document_id, "attempts": attempts},
        )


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


@pytest.mark.db
async def test_processes_an_upload_after_answering(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    uploaded = await upload(client, "horarios.md", MARKDOWN)

    assert uploaded.json()["status"] == "pending"
    assert await statuses(client) == [("ready", None, 1)]


@pytest.mark.db
async def test_listing_retries_a_failed_document_once_its_wait_in_the_queue_is_over(
    client: AsyncClient, db_engine: AsyncEngine, embeddings: FakeEmbeddings
) -> None:
    embeddings.error = EmbeddingError("status 503")
    document_id = (await upload(client, "horarios.md", MARKDOWN)).json()["id"]
    embeddings.error = None

    too_soon = await statuses(client)
    runs_before_the_wait = len(embeddings.calls)
    async with db_engine.begin() as connection:
        await connection.execute(
            text("UPDATE documents SET updated_at = now() - interval '1 hour' WHERE id = :id"),
            {"id": document_id},
        )
    await statuses(client)
    retried = await statuses(client)

    assert too_soon == [("pending", None, 0)]
    assert runs_before_the_wait == 1
    assert retried == [("ready", None, 1)]


@pytest.mark.db
async def test_listing_queues_again_a_document_whose_run_was_lost(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    document_id = (await upload(client, "horarios.md", MARKDOWN)).json()["id"]
    await lose_the_run(db_engine, document_id)

    await statuses(client)
    recovered = await statuses(client)

    assert recovered == [("ready", None, 1)]


@pytest.mark.db
async def test_listing_ends_in_error_a_lost_document_without_attempts_left(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    document_id = (await upload(client, "horarios.md", MARKDOWN)).json()["id"]
    await lose_the_run(db_engine, document_id, attempts=MAX_PROCESSING_ATTEMPTS)

    assert await statuses(client) == [("error", "PROCESSING_FAILED", 0)]


@pytest.mark.db
async def test_listing_never_touches_another_owner_documents(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    other_id = (await upload(client, "horarios.md", MARKDOWN, owner="user_owner_b")).json()["id"]
    await lose_the_run(db_engine, other_id)

    await statuses(client, owner="user_owner_a")

    async with db_engine.connect() as connection:
        status = (
            await connection.execute(
                text("SELECT status FROM documents WHERE id = :id"), {"id": other_id}
            )
        ).scalar_one()
    assert status == "processing"
