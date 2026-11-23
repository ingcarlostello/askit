from askit_api.core.errors import AppError


class LinkNotFoundError(AppError):
    """No business has a link at that address (plan, 8.2): the page shows its
    not-found state."""

    code = "LINK_NOT_FOUND"
    status_code = 404


class WidgetNotFoundError(AppError):
    """No business has a widget with that key (plan, 8.3d)."""

    code = "WIDGET_NOT_FOUND"
    status_code = 404


class ChatNotAvailableError(AppError):
    """The channel can't answer now (plan, 8.2 and 8.3; design 2e): it's off, its
    business has no name, its owner isn't on the owner list (until 8.4), a
    widget has no sites, or the month's questions are used. The visitor isn't
    told which, nor the business's channel."""

    code = "CHAT_NOT_AVAILABLE"
    status_code = 403


class SiteNotAllowedError(AppError):
    """The site that hosts the widget isn't on the owner's list, or was removed
    while the window was open (design 2f: reload the page)."""

    code = "SITE_NOT_ALLOWED"
    status_code = 403


class EmbedTokenExpiredError(AppError):
    """The window's embed token expired after its 12 hours, or isn't one the API
    signed for this widget (design 2f: reload the page, which signs a new one)."""

    code = "EMBED_TOKEN_EXPIRED"
    status_code = 403
