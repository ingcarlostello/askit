from askit_api.businesses.helpers import PublicSlugProblem
from askit_api.core.errors import AppError


class DashboardNotAvailableError(AppError):
    """A signed-in account without the dashboard: never comp, never paid, or
    its ended plan's data is gone (plan, 8.4). The web sends it to the demo."""

    code = "DASHBOARD_NOT_AVAILABLE"
    status_code = 403


class InvalidLinkAddressError(AppError):
    """An address against the link's rules: `reason` is "format" (3 to 40
    lowercase letters, digits and inner dashes) or "reserved" (one that would
    pass for Askit or one of its pages)."""

    code = "INVALID_LINK_ADDRESS"
    status_code = 422

    def __init__(self, reason: PublicSlugProblem) -> None:
        super().__init__({"reason": reason})


class LinkAddressTakenError(AppError):
    """Another business has that address, for its link or its demo."""

    code = "LINK_ADDRESS_TAKEN"
    status_code = 409


class LinkAddressAlreadySetError(AppError):
    """The owner sets the link's address once (plan, 8.3); support changes it."""

    code = "LINK_ADDRESS_ALREADY_SET"
    status_code = 409
