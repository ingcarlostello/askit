"""Row-Level Security on documents and chunks, tested on its own: the queries
here are deliberately unfiltered, so only the policies keep businesses apart."""

from dataclasses import dataclass
from uuid import UUID

import pytest
from sqlalchemy import delete, func, select, text, update
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine, AsyncSession, async_sessionmaker

from askit_api.core.db import bind_business
from askit_api.documents.constants import EMBEDDING_DIMENSIONS
from askit_api.documents.models import Chunk, Document

pytestmark = pytest.mark.db

type Sessions = async_sessionmaker[AsyncSession]

ZERO_EMBEDDING = "[" + ",".join(["0"] * EMBEDDING_DIMENSIONS) + "]"


@dataclass(frozen=True)
class SeededBusiness:
    id: UUID
    document_id: UUID


async def seed_business(connection: AsyncConnection, owner_user_id: str) -> SeededBusiness:
    """As the owner (no RLS): a business with one document and one chunk."""
    business_id = (
        await connection.execute(
            text("INSERT INTO businesses (owner_user_id) VALUES (:owner) RETURNING id"),
            {"owner": owner_user_id},
        )
    ).scalar_one()
    document_id = (
        await connection.execute(
            text(
                "INSERT INTO documents (business_id, file_name, format, source, size_bytes)"
                " VALUES (:business_id, 'menu.pdf', 'pdf', 'upload', 1024) RETURNING id"
            ),
            {"business_id": business_id},
        )
    ).scalar_one()
    await connection.execute(
        text(
            "INSERT INTO chunks (business_id, document_id, position, source_name, content,"
            " location, embedding, embedding_model) VALUES (:business_id, :document_id, 0,"
            " 'menu.pdf', 'Paella: 18 USD', CAST(:location AS jsonb),"
            " CAST(:embedding AS vector), 'voyage-4')"
        ),
        {
            "business_id": business_id,
            "document_id": document_id,
            "location": '{"kind": "page", "page": 1}',
            "embedding": ZERO_EMBEDDING,
        },
    )
    return SeededBusiness(id=business_id, document_id=document_id)


@pytest.fixture
async def businesses(db_engine: AsyncEngine) -> tuple[SeededBusiness, SeededBusiness]:
    async with db_engine.begin() as connection:
        return (
            await seed_business(connection, "user_owner_a"),
            await seed_business(connection, "user_owner_b"),
        )


async def visible_business_ids(session: AsyncSession) -> tuple[set[UUID], set[UUID]]:
    documents = set((await session.scalars(select(Document.business_id))).all())
    chunks = set((await session.scalars(select(Chunk.business_id))).all())
    return documents, chunks


async def test_the_app_role_cannot_bypass_row_level_security(app_sessions: Sessions) -> None:
    async with app_sessions() as session:
        role = (
            await session.execute(
                text(
                    "SELECT rolname, rolsuper, rolbypassrls FROM pg_roles"
                    " WHERE rolname = current_user"
                )
            )
        ).one()
        owners = (
            await session.execute(
                text(
                    "SELECT DISTINCT tableowner FROM pg_tables"
                    " WHERE tablename IN ('documents', 'chunks')"
                )
            )
        ).scalars()
        table_owners = set(owners)

    assert tuple(role) == ("askit_app", False, False)
    assert "askit_app" not in table_owners


async def test_a_bound_session_sees_only_its_business_rows(
    app_sessions: Sessions, businesses: tuple[SeededBusiness, SeededBusiness]
) -> None:
    business_a, _ = businesses

    async with app_sessions() as session:
        await bind_business(session, business_a.id)
        documents, chunks = await visible_business_ids(session)

    assert documents == chunks == {business_a.id}


async def test_an_unbound_session_sees_nothing_even_on_a_connection_used_before(
    app_sessions: Sessions, businesses: tuple[SeededBusiness, SeededBusiness]
) -> None:
    business_a, _ = businesses
    async with app_sessions() as session:
        await bind_business(session, business_a.id)
        backend_pid = (await session.execute(text("SELECT pg_backend_pid()"))).scalar_one()
        assert await visible_business_ids(session) == ({business_a.id}, {business_a.id})
        await session.commit()

    async with app_sessions() as session:
        same_connection = (await session.execute(text("SELECT pg_backend_pid()"))).scalar_one()
        documents, chunks = await visible_business_ids(session)

    assert same_connection == backend_pid
    assert documents == chunks == set()


async def test_a_bound_session_cannot_write_a_row_for_another_business(
    app_sessions: Sessions, businesses: tuple[SeededBusiness, SeededBusiness]
) -> None:
    business_a, business_b = businesses

    async with app_sessions() as session:
        await bind_business(session, business_a.id)
        session.add(
            Document(
                business_id=business_b.id,
                file_name="intruder.pdf",
                format="pdf",
                source="upload",
                size_bytes=10,
            )
        )
        with pytest.raises(DBAPIError, match="row-level security"):
            await session.flush()


async def test_a_bound_session_cannot_change_or_delete_another_business_rows(
    app_sessions: Sessions,
    businesses: tuple[SeededBusiness, SeededBusiness],
    db_engine: AsyncEngine,
) -> None:
    business_a, business_b = businesses

    async with app_sessions() as session:
        await bind_business(session, business_a.id)
        renamed = await session.scalars(
            update(Document)
            .where(Document.business_id == business_b.id)
            .values(file_name="x")
            .returning(Document.id)
        )
        renamed_ids = renamed.all()
        deleted = await session.scalars(
            delete(Chunk).where(Chunk.business_id == business_b.id).returning(Chunk.id)
        )
        deleted_ids = deleted.all()
        await session.commit()

    assert renamed_ids == deleted_ids == []
    async with db_engine.connect() as connection:
        file_name = (
            await connection.execute(
                text("SELECT file_name FROM documents WHERE business_id = :id"),
                {"id": business_b.id},
            )
        ).scalar_one()
        chunks_left = (
            await connection.execute(
                text("SELECT count(*) FROM chunks WHERE business_id = :id"), {"id": business_b.id}
            )
        ).scalar_one()
    assert (file_name, chunks_left) == ("menu.pdf", 1)


async def test_the_binding_survives_a_commit(
    app_sessions: Sessions, businesses: tuple[SeededBusiness, SeededBusiness]
) -> None:
    business_a, _ = businesses

    async with app_sessions() as session:
        await bind_business(session, business_a.id)
        before = await visible_business_ids(session)
        await session.commit()
        after = await visible_business_ids(session)

    assert before == after == ({business_a.id}, {business_a.id})


async def test_binding_applies_to_a_transaction_already_open(
    app_sessions: Sessions, businesses: tuple[SeededBusiness, SeededBusiness]
) -> None:
    business_a, _ = businesses

    async with app_sessions() as session:
        await session.execute(text("SELECT 1"))
        assert session.in_transaction()
        await bind_business(session, business_a.id)
        documents, chunks = await visible_business_ids(session)

    assert documents == chunks == {business_a.id}


async def test_a_chunk_cannot_point_at_another_business_document(
    db_engine: AsyncEngine, businesses: tuple[SeededBusiness, SeededBusiness]
) -> None:
    business_a, business_b = businesses

    with pytest.raises(IntegrityError):
        async with db_engine.begin() as connection:
            await connection.execute(
                text(
                    "INSERT INTO chunks (business_id, document_id, position, source_name,"
                    " content, location, embedding, embedding_model) VALUES (:business_id,"
                    " :document_id, 1, 'menu.pdf', 'x', CAST('{}' AS jsonb),"
                    " CAST(:embedding AS vector), 'voyage-4')"
                ),
                {
                    "business_id": business_a.id,
                    "document_id": business_b.document_id,
                    "embedding": ZERO_EMBEDDING,
                },
            )


async def test_an_embedding_round_trips_through_the_app_role(
    app_sessions: Sessions, businesses: tuple[SeededBusiness, SeededBusiness]
) -> None:
    business_a, _ = businesses
    embedding = [index / EMBEDDING_DIMENSIONS for index in range(EMBEDDING_DIMENSIONS)]

    async with app_sessions() as session:
        await bind_business(session, business_a.id)
        session.add(
            Chunk(
                business_id=business_a.id,
                document_id=business_a.document_id,
                position=1,
                source_name="menu.pdf",
                content="Paella: 18 USD",
                location={"kind": "page", "page": 2},
                embedding=embedding,
                embedding_model="voyage-4",
            )
        )
        await session.commit()
        stored = (await session.scalars(select(Chunk.embedding).where(Chunk.position == 1))).one()
        count = (await session.execute(select(func.count()).select_from(Chunk))).scalar_one()

    # pgvector stores float4 and travels as text: equal at single precision.
    assert list(stored) == pytest.approx(embedding, rel=1e-6)
    assert count == 2
