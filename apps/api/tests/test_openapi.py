"""The OpenAPI the web's types are generated from (rules, 7) must say what the
API really answers."""

import json
from typing import Any

from askit_api.main import create_app
from tests.conftest import make_settings

# The dashboard's endpoints: all of them go through get_dashboard_owner, so an
# account off the owner list gets 403 DASHBOARD_NOT_AVAILABLE (plan, 7g).
DASHBOARD_PATHS = (
    "/businesses",
    "/assistant",
    "/documents",
    "/chat/test",
    "/conversations",
    "/suggested-questions",
    "/widget",
)


# Any: an OpenAPI document is free-form JSON.
def openapi() -> dict[str, Any]:
    return create_app(make_settings()).openapi()


def test_every_dashboard_operation_documents_the_403() -> None:
    dashboard = {
        f"{method.upper()} {path}": operation["responses"]
        for path, operations in openapi()["paths"].items()
        if path.startswith(DASHBOARD_PATHS)
        for method, operation in operations.items()
    }

    assert dashboard
    assert [name for name, responses in dashboard.items() if "403" not in responses] == []


def test_no_operation_documents_fastapis_validation_body() -> None:
    # The API answers a 422 with its own error body, never {"detail": [...]}.
    assert "HTTPValidationError" not in json.dumps(openapi())
