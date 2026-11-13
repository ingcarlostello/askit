import json
from collections.abc import Iterator
from uuid import uuid4

import pytest
import sentry_sdk
from httpx import ASGITransport, AsyncClient
from sentry_sdk.envelope import Envelope
from sentry_sdk.transport import Transport
from sentry_sdk.types import Event

from askit_api.core.monitoring import init_monitoring, report_unexpected, scrub_event
from askit_api.main import create_app
from tests.conftest import make_settings

# The deployed commit, as Railway passes it.
TEST_RELEASE = "4f2a9c1e7b3d5a60c8e1f2b3a4d5c6e7f8091a2b"


class RecordingTransport(Transport):
    """Keeps the events instead of sending them."""

    def __init__(self) -> None:
        super().__init__()
        self.events: list[Event] = []

    def capture_envelope(self, envelope: Envelope) -> None:
        event = envelope.get_event()
        if event is not None:
            self.events.append(event)


@pytest.fixture
def sent() -> Iterator[RecordingTransport]:
    transport = RecordingTransport()
    init_monitoring(
        "https://public@o0.ingest.sentry.io/0", "test", release=TEST_RELEASE, transport=transport
    )
    yield transport
    sentry_sdk.get_client().close()
    sentry_sdk.get_global_scope().set_client(None)


async def test_reports_an_unexpected_error_once_without_what_was_asked(
    sent: RecordingTransport,
) -> None:
    # Made at run time: the event carries source lines, and these must not be in them.
    question, email, token, cookie, query = (uuid4().hex for _ in range(5))
    app = create_app(make_settings())

    @app.post("/boom")
    async def boom() -> None:
        raise RuntimeError(f"{question} {email}@example.com")

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            f"/boom?q={query}",
            json={"question": question},
            headers={"Authorization": f"Bearer {token}", "Cookie": f"__session={cookie}"},
        )

    assert response.status_code == 500
    assert response.json() == {"error": {"code": "INTERNAL_ERROR", "params": {}}}
    assert len(sent.events) == 1
    event = sent.events[0]
    assert event["exception"]["values"][-1]["type"] == "RuntimeError"
    assert event["request"] == {"method": "POST", "url": "http://test/boom"}
    sent_text = json.dumps(event, default=str)
    for private in (question, email, token, cookie, query):
        assert private not in sent_text


def test_keeps_where_the_error_happened_and_drops_what_was_sent() -> None:
    question = "¿Tienen parqueadero?"
    event: Event = {
        "request": {
            "method": "POST",
            "url": "https://api.askit.site/chat/demo?q=hola",
            "query_string": "q=hola",
            "headers": {"Authorization": "Bearer secret"},
            "cookies": {"__session": "secret"},
            "data": {"question": question},
        },
        "user": {"ip_address": "203.0.113.7"},
        "extra": {"question": question},
        "exception": {"values": [{"type": "ValueError", "value": question}]},
        "breadcrumbs": {
            "values": [
                {
                    "category": "httplib",
                    "data": {
                        "method": "POST",
                        "url": "https://api.deepseek.com/chat?key=x",
                        "status_code": 500,
                        "body": question,
                    },
                }
            ]
        },
    }

    scrubbed = scrub_event(event, {})

    assert scrubbed["request"] == {"method": "POST", "url": "https://api.askit.site/chat/demo"}
    assert "user" not in scrubbed
    assert "extra" not in scrubbed
    assert scrubbed["exception"]["values"] == [{"type": "ValueError", "value": ""}]
    breadcrumbs = scrubbed["breadcrumbs"]
    assert isinstance(breadcrumbs, dict)
    assert breadcrumbs["values"][0]["data"] == {
        "method": "POST",
        "url": "https://api.deepseek.com/chat",
        "status_code": 500,
    }


def test_an_event_is_filed_under_the_deployed_release(sent: RecordingTransport) -> None:
    report_unexpected(RuntimeError("boom"))

    assert [event.get("release") for event in sent.events] == [TEST_RELEASE]


def test_a_log_line_from_outside_the_api_loses_its_text() -> None:
    # What uvicorn's access log writes: the caller's IP and the path with its query.
    access_line = '203.0.113.7:51234 - "POST /chat/demo?q=hola HTTP/1.1" 200'
    event: Event = {
        "breadcrumbs": {
            "values": [
                {"type": "log", "category": "uvicorn.access", "message": access_line},
                {
                    "type": "log",
                    "category": "askit_api.demo.service",
                    "message": "demo_limit_reached",
                },
            ]
        }
    }

    scrubbed = scrub_event(event, {})

    breadcrumbs = scrubbed["breadcrumbs"]
    assert isinstance(breadcrumbs, dict)
    # The API's own lines carry ids and codes only (rules, 16), so they stay.
    assert [crumb["message"] for crumb in breadcrumbs["values"]] == ["", "demo_limit_reached"]
