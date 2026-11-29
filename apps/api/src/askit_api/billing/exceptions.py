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


class BillingNotOpenError(AppError):
    """Buying isn't open to this account yet: until Polar approves Askit, only
    BILLING_TESTER_IDS can (plan, 8.4). The web shows "Pro opens soon"."""

    code = "BILLING_NOT_OPEN"
    status_code = 403


class InvalidReturnUrlError(AppError):
    """A page to come back to that isn't on one of the API's allowed origins."""

    code = "INVALID_RETURN_URL"
    status_code = 422


class SubscriptionActiveError(AppError):
    """A checkout for an account that already has the dashboard, or whose
    subscription is still alive: it updates its payment in Polar's portal."""

    code = "SUBSCRIPTION_ACTIVE"
    status_code = 409


class CheckoutNotFoundError(AppError):
    """No checkout of this account by that id."""

    code = "CHECKOUT_NOT_FOUND"
    status_code = 404


class SubscriptionNotFoundError(AppError):
    """Polar's portal for an account that never subscribed."""

    code = "SUBSCRIPTION_NOT_FOUND"
    status_code = 404


class AccountDeletedError(AppError):
    """An account deleted with its data, whose session hasn't ended yet (plan,
    8.7): nothing of it is created or written again."""

    code = "ACCOUNT_DELETED"
    status_code = 403


class SubscriptionEndedError(AppError):
    """The dashboard once the plan ended, or a failed renewal outlived its
    grace: only Billing stays open (plan, 10.3)."""

    code = "SUBSCRIPTION_ENDED"
    status_code = 403
