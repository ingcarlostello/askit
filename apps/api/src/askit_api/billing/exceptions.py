from askit_api.core.errors import AppError


class InvalidWebhookSignatureError(AppError):
    """A delivery without a valid signature: not from Polar, or too old."""

    code = "WEBHOOK_SIGNATURE_INVALID"
    status_code = 403


class WebhookTooLargeError(AppError):
    code = "REQUEST_TOO_LARGE"
    status_code = 413
