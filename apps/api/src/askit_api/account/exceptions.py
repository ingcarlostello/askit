from askit_api.core.errors import AppError


class ReverificationRequiredError(AppError):
    """Deleting the account needs the person to prove who they are again:
    their first factor is older than REVERIFY_WITHIN, or the session doesn't
    say. The web asks Clerk for it and tries again (plan, 8.7e2)."""

    code = "REVERIFICATION_REQUIRED"
    status_code = 403


class DemoOwnerError(AppError):
    """The account owns a demo business, which only loses its mark as the
    owner role (scripts/set_demo_business.py --clear) before it can go."""

    code = "DEMO_BUSINESS_OWNER"
    status_code = 409
