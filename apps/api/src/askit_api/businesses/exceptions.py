from askit_api.core.errors import AppError


class DashboardNotAvailableError(AppError):
    """A signed-in account that isn't on the dashboard's owner list (plan, 7g):
    the web sends it to the demo."""

    code = "DASHBOARD_NOT_AVAILABLE"
    status_code = 403
