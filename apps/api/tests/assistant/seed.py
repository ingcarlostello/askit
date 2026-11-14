"""The Assistant's settings, written directly as the owner role (no RLS)."""

from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection


async def seed_settings(connection: AsyncConnection, business_id: UUID, name: str) -> None:
    await connection.execute(
        text("INSERT INTO assistant_settings (business_id, name) VALUES (:business_id, :name)"),
        {"business_id": business_id, "name": name},
    )
