"""Usage and its notice (plan, 8.6a), through the API as askit_app with
Row-Level Security. Questions are seeded at known times, the clock is fixed,
and the owner's days are Bogota's."""

from datetime import UTC, date, datetime, timedelta
from uuid import UUID

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from askit_api.core.config import get_settings
from askit_api.limits.dependencies import get_now
from askit_api.limits.helpers import Period
from askit_api.usage import repository
from tests.billing.seed import PERIOD_END, PERIOD_START, seed_subscription
from tests.conftest import TEST_APP_DATABASE_URL, bearer, make_settings
from tests.uncovered.seed import add_business
from tests.usage.seed import add_document, add_question, set_month_count, set_test_count

pytestmark = pytest.mark.db

NOW = datetime(2026, 11, 28, 15, 0, tzinfo=UTC)
NOVEMBER = Period(datetime(2026, 11, 1, tzinfo=UTC), datetime(2026, 12, 1, tzinfo=UTC))
POLAR_PERIOD = Period(PERIOD_START, PERIOD_END)
BOGOTA = {"tz": "America/Bogota"}


def utc(month: int, day: int, hour: int, minute: int = 0) -> datetime:
    return datetime(2026, month, day, hour, minute, tzinfo=UTC)


@pytest.fixture(autouse=True)
def clock(app: FastAPI) -> None:
    app.dependency_overrides[get_now] = lambda: NOW


@pytest.fixture
async def esquina(db_engine: AsyncEngine) -> UUID:
    """The signed-in comp owner's business."""
    async with db_engine.begin() as connection:
        return await add_business(connection, "user_owner_a")


async def test_usage_counts_the_month_s_customers_by_day_channel_language_and_result(
    client: AsyncClient, db_engine: AsyncEngine, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        # The month's first hours are Oct 31's evening in Bogota.
        await add_question(connection, esquina, utc(11, 1, 2))
        await add_question(
            connection, esquina, utc(11, 20, 12), language="en", reason="NOT_ANSWERABLE"
        )
        await add_question(
            connection, esquina, utc(11, 28, 14), channel="widget", reason="OFF_TOPIC"
        )
        # Nov 27's night in Bogota.
        await add_question(connection, esquina, utc(11, 28, 3), channel="widget", language="en")
        # Not counted toward the plan.
        await add_question(connection, esquina, utc(11, 28, 10), channel="test")
        await add_question(
            connection, esquina, utc(11, 15, 9), channel="demo", reason="NOT_ANSWERABLE"
        )
        # October in UTC, though Oct 31 in Bogota too: another period.
        await add_question(connection, esquina, utc(10, 31, 23))
        # The counter the limit enforces, whatever the messages say.
        await set_month_count(connection, esquina, NOVEMBER, 2)
        await add_document(connection, esquina, 1024)
        await add_document(connection, esquina, 2048)
        await set_test_count(connection, esquina, date(2026, 11, 28), 2)

    response = await client.get("/usage", params=BOGOTA, headers=bearer())

    assert response.status_code == 200
    body = response.json()
    questions = body.pop("questions")
    period = questions.pop("period")
    assert questions == {"used": 2, "limit": 3, "level": None}
    assert (datetime.fromisoformat(period["start"]), datetime.fromisoformat(period["end"])) == (
        NOVEMBER.start,
        NOVEMBER.end,
    )
    assert (period["kind"], period["renews"]) == ("calendar_month", True)
    test_today = body.pop("test_today")
    assert datetime.fromisoformat(test_today.pop("resets_at")) == utc(11, 29, 0)
    assert test_today == {"questions_per_day": 5, "questions_left": 3}
    days = {day["day"]: day["questions"] for day in body.pop("days")}
    assert (len(days), min(days), max(days)) == (31, "2026-10-31", "2026-11-30")
    assert {day: asked for day, asked in days.items() if asked} == {
        "2026-10-31": 1,
        "2026-11-20": 1,
        "2026-11-27": 1,
        "2026-11-28": 1,
    }
    assert body == {
        "storage": {"used_bytes": 3072, "limit_bytes": 1024 * 1024},
        "today": "2026-11-28",
        "channels": {"link": 2, "widget": 2},
        "languages": {"en": 2, "es": 2},
        "results": {"answered": 2, "not_documented": 1, "off_topic": 1},
        "not_counted": {"test": 1, "demo": 1},
    }


async def test_a_subscriber_counts_by_polar_s_period_until_a_canceled_plan_ends_it(
    client: AsyncClient, db_engine: AsyncEngine
) -> None:
    async with db_engine.begin() as connection:
        await seed_subscription(connection, "user_buyer")
        business = await add_business(connection, "user_buyer")
        await add_question(connection, business, PERIOD_START - timedelta(minutes=1))
        await add_question(connection, business, PERIOD_START)
        await set_month_count(connection, business, POLAR_PERIOD, 1)

    usage = (await client.get("/usage", params=BOGOTA, headers=bearer("user_buyer"))).json()

    assert usage["questions"]["used"] == 1
    assert (usage["questions"]["period"]["kind"], usage["questions"]["period"]["renews"]) == (
        "billing_cycle",
        True,
    )
    assert datetime.fromisoformat(usage["questions"]["period"]["end"]) == PERIOD_END
    assert (usage["channels"]["link"], usage["days"][0]) == (
        1,
        {"day": "2026-11-10", "questions": 1},
    )

    async with db_engine.begin() as connection:
        await connection.execute(
            text(
                "UPDATE subscriptions SET cancel_at_period_end = true, canceled_at = :now,"
                " ends_at = :end"
            ),
            {"now": NOW, "end": PERIOD_END},
        )
    notice = (await client.get("/usage/notice", headers=bearer("user_buyer"))).json()

    assert notice["period"]["renews"] is False


async def test_the_notice_is_near_from_80_percent_and_reached_at_the_limit(
    app: FastAPI, client: AsyncClient, db_engine: AsyncEngine, esquina: UUID
) -> None:
    settings = make_settings(TEST_APP_DATABASE_URL).model_copy(
        update={"monthly_question_limit": 10}
    )
    app.dependency_overrides[get_settings] = lambda: settings
    async with db_engine.begin() as connection:
        await set_month_count(connection, esquina, NOVEMBER, 7)

    levels = []
    for used in (7, 8, 10):
        async with db_engine.begin() as connection:
            await connection.execute(
                text("UPDATE monthly_question_counts SET questions = :used"), {"used": used}
            )
        notice = (await client.get("/usage/notice", headers=bearer())).json()
        levels.append((notice["used"], notice["limit"], notice["level"]))

    assert levels == [(7, 10, None), (8, 10, "near"), (10, 10, "reached")]


@pytest.mark.parametrize("params", [{}, {"tz": "Mars/Olympus"}, {"tz": "x" * 65}])
async def test_an_unknown_or_missing_time_zone_is_a_validation_error(
    client: AsyncClient, esquina: UUID, params: dict[str, str]
) -> None:
    response = await client.get("/usage", params=params, headers=bearer())

    assert response.status_code == 422
    assert response.json() == {"error": {"code": "VALIDATION_ERROR", "params": {"fields": ["tz"]}}}


async def test_another_business_s_questions_and_count_never_show(
    client: AsyncClient, db_engine: AsyncEngine, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        fogon = await add_business(connection, "user_owner_b")
        await add_question(connection, fogon, utc(11, 20, 12))
        await add_question(connection, fogon, utc(11, 21, 12), channel="test")
        await set_month_count(connection, fogon, NOVEMBER, 3)
        await add_document(connection, fogon, 4096)

    usage = (await client.get("/usage", params=BOGOTA, headers=bearer())).json()

    assert (usage["questions"]["used"], usage["questions"]["level"]) == (0, None)
    assert usage["storage"]["used_bytes"] == 0
    assert sum(day["questions"] for day in usage["days"]) == 0
    assert usage["channels"] == {"link": 0, "widget": 0}
    assert usage["not_counted"] == {"test": 0, "demo": 0}


async def test_the_reads_filter_by_business_on_their_own_without_rls(
    db_engine: AsyncEngine, esquina: UUID
) -> None:
    async with db_engine.begin() as connection:
        fogon = await add_business(connection, "user_owner_b")
        await add_question(connection, esquina, utc(11, 20, 12))
        await add_question(connection, fogon, utc(11, 20, 13))
        await add_question(connection, fogon, utc(11, 20, 14), channel="widget")

    # The owner role: Row-Level Security doesn't apply, so only the filter does.
    async with AsyncSession(db_engine) as session:
        groups = await repository.count_questions(session, esquina, NOVEMBER)
        times = await repository.customer_question_times(session, esquina, NOVEMBER)

    assert [(group.channel, group.questions) for group in groups] == [("link", 1)]
    assert times == [utc(11, 20, 12)]


async def test_an_account_without_the_dashboard_gets_neither(client: AsyncClient) -> None:
    for path, params in (("/usage", BOGOTA), ("/usage/notice", {})):
        response = await client.get(path, params=params, headers=bearer("user_visitor"))

        assert response.status_code == 403
        assert response.json()["error"]["code"] == "DASHBOARD_NOT_AVAILABLE"
