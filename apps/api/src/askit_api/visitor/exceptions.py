from askit_api.core.errors import AppError


class LinkNotFoundError(AppError):
    """No business has a link at that address (plan, 8.2): the page shows its
    not-found state."""

    code = "LINK_NOT_FOUND"
    status_code = 404


class ChatNotAvailableError(AppError):
    """The link can't answer now (plan, 8.2; design 2e): it's off, its business
    has no name, its owner isn't on the owner list (until 8.4), or the month's
    questions are used. The visitor isn't told which, nor the business's
    channel."""

    code = "CHAT_NOT_AVAILABLE"
    status_code = 403
