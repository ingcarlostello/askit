from askit_api.core.errors import AppError


class BusinessNotFoundError(AppError):
    """No business with the id the evaluation asked about."""

    code = "BUSINESS_NOT_FOUND"
    status_code = 404
