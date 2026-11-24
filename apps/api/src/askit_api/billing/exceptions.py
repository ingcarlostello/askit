from askit_api.core.errors import AppError


class InvalidWebhookSignatureError(AppError):
    """A delivery without a valid signature: not from Polar, or too old."""

    code = "WEBHOOK_SIGNATURE_INVALID"
    status_code = 403


class WebhookTooLargeError(AppError):
    code = "REQUEST_TOO_LARGE"
    status_code = 413


class SubscriptionPendingError(AppError):
    """The dashboard while a payment is on its way: the web shows "Setting up
    your assistant" (8.4e)."""

    code = "SUBSCRIPTION_PENDING"
    status_code = 403


class SubscriptionEndedError(AppError):
    """The dashboard once the plan ended, or a failed renewal outlived its
    grace: only Billing stays open (plan, 10.3)."""

    code = "SUBSCRIPTION_ENDED"
    status_code = 403
