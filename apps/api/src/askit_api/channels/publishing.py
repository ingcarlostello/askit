"""Publishing a business's link as the owner role, what
scripts/set_public_link.py does (plan, 8.2): its address, then the link on or
off. The app role can do neither (migration 0010), so this runs on an owner
connection, outside the API's request path."""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Literal
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from askit_api.businesses.constants import RETIRED_SLUG_FOR
from askit_api.businesses.helpers import public_slug_problem

type LinkRefusal = Literal[
    "no_business",
    "demo_business",
    "format",
    "reserved",
    "demo_slug",
    "taken",
    "retired",
    "no_address",
]


@dataclass(frozen=True)
class LinkChange:
    """A new address, the link on or off, or both; None leaves each as it is."""

    slug: str | None = None
    is_enabled: bool | None = None
    # Lets Askit's own business take a reserved address, like /c/help.
    allow_reserved: bool = False


@dataclass(frozen=True)
class LinkState:
    business_id: UUID
    slug: str | None
    is_enabled: bool
    # A link only answers once its business has a name (plan, 8.2c).
    has_name: bool


class LinkRefusedError(Exception):
    """Nothing changed: `reason` says why."""

    def __init__(self, reason: LinkRefusal) -> None:
        super().__init__(reason)
        self.reason = reason


async def set_public_link(
    connection: AsyncConnection, owner_user_id: str, change: LinkChange
) -> LinkState:
    """Applies `change` to the account's business within the caller's
    transaction, which a LinkRefusedError rolls back whole."""
    business_id, slug = await _lock_business(connection, owner_user_id)
    if change.slug is not None and change.slug != slug:
        await _check_address(connection, change.slug, allow_reserved=change.allow_reserved)
        await connection.execute(
            text("UPDATE businesses SET public_slug = :slug WHERE id = :id"),
            {"slug": change.slug, "id": business_id},
        )
        slug = change.slug
    if change.is_enabled is not None:
        if change.is_enabled and slug is None:
            raise LinkRefusedError("no_address")
        await connection.execute(
            text(
                "INSERT INTO channel_settings (business_id, link_enabled) VALUES (:id, :on)"
                " ON CONFLICT (business_id) DO UPDATE"
                " SET link_enabled = excluded.link_enabled, updated_at = now()"
            ),
            {"id": business_id, "on": change.is_enabled},
        )
    return await _state(connection, business_id, slug)


async def _lock_business(
    connection: AsyncConnection, owner_user_id: str
) -> tuple[UUID, str | None]:
    """The business's id and address, locked until the transaction ends."""
    business = (
        await connection.execute(
            text(
                "SELECT id, demo_slug, public_slug FROM businesses"
                " WHERE owner_user_id = :owner FOR UPDATE"
            ),
            {"owner": owner_user_id},
        )
    ).one_or_none()
    if business is None:
        raise LinkRefusedError("no_business")
    if business.demo_slug is not None:
        raise LinkRefusedError("demo_business")
    return business.id, business.public_slug


async def _check_address(connection: AsyncConnection, slug: str, *, allow_reserved: bool) -> None:
    """The address's own rules, then that no other business uses it, as a
    demo's address or as a link's, and that no deleted business had it in the
    last 12 months (plan, 8.4d)."""
    problem = public_slug_problem(slug, allow_reserved=allow_reserved)
    if problem is not None:
        raise LinkRefusedError(problem)
    used_by = (
        await connection.execute(
            text(
                "SELECT demo_slug = :slug AS is_demo FROM businesses"
                " WHERE demo_slug = :slug OR public_slug = :slug LIMIT 1"
            ),
            {"slug": slug},
        )
    ).one_or_none()
    if used_by is not None:
        raise LinkRefusedError("demo_slug" if used_by.is_demo else "taken")
    retired = (
        await connection.execute(
            text("SELECT 1 FROM retired_public_slugs WHERE slug = :slug AND retired_at > :since"),
            {"slug": slug, "since": datetime.now(UTC) - RETIRED_SLUG_FOR},
        )
    ).one_or_none()
    if retired is not None:
        raise LinkRefusedError("retired")


async def _state(connection: AsyncConnection, business_id: UUID, slug: str | None) -> LinkState:
    row = (
        await connection.execute(
            text(
                "SELECT"
                " coalesce((SELECT link_enabled FROM channel_settings WHERE business_id = :id),"
                " false) AS is_enabled,"
                " coalesce((SELECT name IS NOT NULL FROM assistant_settings"
                " WHERE business_id = :id), false) AS has_name"
            ),
            {"id": business_id},
        )
    ).one()
    return LinkState(
        business_id=business_id, slug=slug, is_enabled=row.is_enabled, has_name=row.has_name
    )
