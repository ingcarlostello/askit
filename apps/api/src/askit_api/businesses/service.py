import logging
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.billing import repository as billing_repository
from askit_api.billing.exceptions import AccountDeletedError
from askit_api.billing.service import BillingService
from askit_api.businesses import repository
from askit_api.businesses.constants import RETIRED_SLUG_FOR
from askit_api.businesses.exceptions import (
    InvalidLinkAddressError,
    LinkAddressAlreadySetError,
    LinkAddressTakenError,
)
from askit_api.businesses.helpers import public_slug_problem
from askit_api.businesses.models import Business
from askit_api.core.db import bind_business
from askit_api.demo import repository as demo_repository
from askit_api.documents import repository as documents_repository
from askit_api.documents.helpers import storage_prefix
from askit_api.storage.base import FileStorage

logger = logging.getLogger(__name__)


class DemoBusinessError(Exception):
    """A demo business isn't deleted: its mark comes off first
    (scripts/set_demo_business.py --clear)."""


@dataclass(frozen=True)
class Deletion:
    """What the deletion core removed, for its script to report."""

    business_id: UUID | None
    originals: int
    retired_slug: str | None


async def delete_owner_data(
    session: AsyncSession,
    storage: FileStorage,
    owner_user_id: str,
    *,
    with_account: bool,
    now: datetime,
) -> Deletion:
    """The deletion core (plan, 8.4d; ADR 0010), which 8.7 keeps. Under the
    business's storage lock, so no upload slips in, its R2 prefix is emptied
    first. Then, in one commit: the business, whose every table follows by
    cascade; its link's address, retired; and with the account, its billing
    and demo rows and its tombstone. A failure anywhere leaves the rows, and a
    rerun repeats both, finding fewer objects or none. As the owner role from
    8.4d's script; from Account (8.7e1) as the app role, which migration 0015
    lets delete only the session's bound business. Raises DemoBusinessError."""
    business = await repository.find_by_owner(session, owner_user_id)
    originals = 0
    retired_slug = None
    if business is not None:
        if business.demo_slug is not None:
            raise DemoBusinessError()
        # As the app role, Row-Level Security lets it delete only the bound business.
        await bind_business(session, business.id)
        await documents_repository.lock_storage(session, business.id)
        originals = await storage.delete_prefix(storage_prefix(business.id))
        retired_slug = business.public_slug
        if retired_slug is not None:
            await repository.retire_slug(session, retired_slug, now)
        await repository.delete_business(session, business.id)
    if with_account:
        await billing_repository.delete_account(session, owner_user_id)
        await demo_repository.delete_counts(session, owner_user_id)
        await billing_repository.write_tombstone(session, owner_user_id, now)
    await session.commit()
    logger.info(
        "owner_data_deleted business_id=%s originals=%s with_account=%s",
        None if business is None else business.id,
        originals,
        with_account,
    )
    return Deletion(
        business_id=None if business is None else business.id,
        originals=originals,
        retired_slug=retired_slug,
    )


async def list_ended_owners(
    session: AsyncSession, billing: BillingService, now: datetime
) -> list[str]:
    """The owners whose plan ended longer ago than its data is kept (plan,
    10.3): their businesses are due for deletion. Never comp, never a demo
    business, never an account that never paid."""
    ended = []
    for _, owner_user_id in await repository.list_owned_businesses(session):
        access = await billing.access_for(owner_user_id, now)
        if access.state == "none" and access.data_kept_until is not None:
            ended.append(owner_user_id)
    return ended


class BusinessService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find(self, business_id: UUID) -> Business | None:
        """A business by its id. Only for callers that never get the id from a
        person: the dashboard finds the business by its signed-in owner."""
        return await repository.find_by_id(self._session, business_id)

    async def find_demo(self, demo_slug: str) -> Business | None:
        """A demo business by its slug; never a business that isn't one."""
        return await repository.find_by_demo_slug(self._session, demo_slug)

    async def find_by_link(self, public_slug: str) -> Business | None:
        """The business whose link has that address, whether it answers or not."""
        return await repository.find_by_public_slug(self._session, public_slug)

    async def find_by_widget_key(self, public_key: str) -> Business | None:
        """The business whose widget's snippet has that key, whether it answers
        or not."""
        return await repository.find_by_public_key(self._session, public_key)

    async def list_demo(self) -> list[Business]:
        return await repository.list_demo_businesses(self._session)

    async def find_for_owner(self, owner_user_id: str) -> Business | None:
        """The owner's business if it has one; unlike ensure_for_owner, never
        creates it (the account's export, plan 8.7d)."""
        return await repository.find_by_owner(self._session, owner_user_id)

    async def ensure_for_owner(self, owner_user_id: str) -> Business:
        """The owner's business, created on their first dashboard request with
        access (comp or paid; ADR 0010), never by the webhook.

        Two first requests at once still create a single business: the losing
        insert waits for the other one to commit and then finds its row.

        Raises AccountDeletedError for an account deleted with its data: its
        session may outlive the deletion (plan, 8.7), and an empty business
        must not come back for it.
        """
        business = await repository.find_by_owner(self._session, owner_user_id)
        if business is not None:
            return business
        if await billing_repository.is_deleted_account(self._session, owner_user_id):
            raise AccountDeletedError()

        created = await repository.insert_unless_owned(self._session, owner_user_id)
        if created is None:
            existing = await repository.find_by_owner(self._session, owner_user_id)
            if existing is None:
                raise RuntimeError("business vanished after a conflicting insert")
            await self._session.commit()
            return existing

        await self._session.commit()
        logger.info("business_created business_id=%s", created.id)
        return created

    async def set_link_address(self, business: Business, slug: str) -> None:
        """Gives the business its link's address, askit.site/c/<slug>, once
        (plan, 8.3): after that, only support changes it, as the owner role
        (scripts/set_public_link.py). Its own address again changes nothing.
        The session must be bound to the business, and the caller commits.

        Raises InvalidLinkAddressError, LinkAddressTakenError and
        LinkAddressAlreadySetError."""
        if business.public_slug == slug:
            return
        if business.public_slug is not None:
            raise LinkAddressAlreadySetError()
        problem = public_slug_problem(slug, allow_reserved=False)
        if problem is not None:
            raise InvalidLinkAddressError(problem)
        # A deleted business's address reads as taken (plan, 8.4d).
        if await repository.is_slug_used(self._session, slug) or await repository.is_slug_retired(
            self._session, slug, since=datetime.now(UTC) - RETIRED_SLUG_FOR
        ):
            raise LinkAddressTakenError()
        outcome = await repository.set_public_slug_once(self._session, business.id, slug)
        if outcome == "taken":
            raise LinkAddressTakenError()
        if outcome == "already_set":
            raise LinkAddressAlreadySetError()
        logger.info("link_address_set business_id=%s", business.id)
