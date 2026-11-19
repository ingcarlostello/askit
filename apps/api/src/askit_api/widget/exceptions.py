from askit_api.core.errors import AppError


class DemoBusinessError(AppError):
    """A demo business has neither a link nor a widget (plan, Phase 8)."""

    code = "DEMO_BUSINESS"
    status_code = 409


class BusinessNameRequiredError(AppError):
    """Nothing is published before the business has a name, which the link and
    the widget show (plan, 8.3)."""

    code = "BUSINESS_NAME_REQUIRED"
    status_code = 409


class InvalidOriginError(AppError):
    """An allowed site that isn't plainly a website: `index` says which, in the
    order sent."""

    code = "INVALID_ORIGIN"
    status_code = 422

    def __init__(self, index: int) -> None:
        super().__init__({"index": index})


class LinkAddressRequiredError(AppError):
    """A link can't be turned on before it has an address."""

    code = "LINK_ADDRESS_REQUIRED"
    status_code = 409
