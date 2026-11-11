"""Sentry: the only module that imports its SDK (rules, 8 and 15)."""

from typing import Any, Final

import sentry_sdk
from sentry_sdk.integrations.logging import LoggingIntegration
from sentry_sdk.transport import Transport
from sentry_sdk.types import DataCollectionUserOptions, Event, Hint

# Nothing about the person or what they sent: no user, cookies, headers,
# bodies, query strings, database values or local variables, which would hold
# the question (rules, 15 and 16).
DATA_COLLECTION: Final[DataCollectionUserOptions] = {
    "user_info": False,
    "cookies": {"mode": "off"},
    "http_headers": {"request": {"mode": "off"}},
    "http_bodies": [],
    "url_query_params": {"mode": "off"},
    "graphql": {"document": False, "variables": False},
    "gen_ai": {"inputs": False, "outputs": False},
    "database_query_data": False,
    "queues": False,
    "stack_frame_variables": False,
}

# What an event keeps of its request and breadcrumbs: which endpoint or
# provider failed, never what was sent.
KEPT_REQUEST_FIELDS: Final = ("method", "url")
KEPT_BREADCRUMB_DATA: Final = ("method", "url", "status_code", "reason")


def init_monitoring(dsn: str | None, environment: str, transport: Transport | None = None) -> None:
    """Starts reporting unexpected errors to Sentry; without a DSN, nothing is
    sent. Tests pass their own transport."""
    if dsn is None:
        return
    sentry_sdk.init(
        dsn=dsn,
        environment=environment,
        data_collection=DATA_COLLECTION,
        before_send=scrub_event,
        # Log records stay breadcrumbs: UnexpectedErrorMiddleware reports the error.
        integrations=[LoggingIntegration(event_level=None)],
        transport=transport,
    )


def report_unexpected(error: BaseException) -> None:
    """Sends an unexpected error to Sentry; does nothing when it's off."""
    sentry_sdk.capture_exception(error)


def without_query(url: str) -> str:
    return url.split("?", 1)[0]


def scrub_event(event: Event, _hint: Hint) -> Event:
    """The last filter before an event leaves, whatever an integration added:
    it keeps where the error happened and drops what was asked. Like the logs,
    it never sends an exception's message, which can carry question text,
    emails or document content (rules, 15 and 16)."""
    request = event.get("request")
    if request is not None:
        kept: dict[str, object] = {
            field: request[field] for field in KEPT_REQUEST_FIELDS if field in request
        }
        if "url" in kept:
            kept["url"] = without_query(str(kept["url"]))
        event["request"] = kept
    event.pop("user", None)
    event.pop("extra", None)
    for exception in event.get("exception", {}).get("values", []):
        exception["value"] = ""
    breadcrumbs = event.get("breadcrumbs")
    # Sentry sends them as a plain dict unless it trimmed them on the way.
    if isinstance(breadcrumbs, dict):
        for breadcrumb in breadcrumbs.get("values", []):
            scrub_breadcrumb(breadcrumb)
    return event


# Any: a breadcrumb is free-form JSON, whatever its integration put in it.
def scrub_breadcrumb(breadcrumb: dict[str, Any]) -> None:
    data = breadcrumb.get("data")
    if not data:
        return
    kept = {key: data[key] for key in KEPT_BREADCRUMB_DATA if key in data}
    if "url" in kept:
        kept["url"] = without_query(str(kept["url"]))
    breadcrumb["data"] = kept
