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


class UnsupportedLogoFormatError(AppError):
    """A logo that isn't a PNG, JPEG or WebP, by its extension or by its real
    content."""

    code = "UNSUPPORTED_LOGO_FORMAT"
    status_code = 422


class LogoTooLargeError(AppError):
    code = "LOGO_TOO_LARGE"
    status_code = 422

    def __init__(self, limit_bytes: int) -> None:
        super().__init__({"limit_bytes": limit_bytes})


class LogoUnreadableError(AppError):
    """A JPEG whose segments don't add up to a picture: damaged or cut."""

    code = "LOGO_UNREADABLE"
    status_code = 422


class LogoNotFoundError(AppError):
    """No business has that key, or it has no logo."""

    code = "LOGO_NOT_FOUND"
    status_code = 404
