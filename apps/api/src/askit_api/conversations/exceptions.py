from askit_api.core.errors import AppError


class ConversationNotFoundError(AppError):
    """No such conversation in this business, or not one of this channel."""

    code = "CONVERSATION_NOT_FOUND"
    status_code = 404
