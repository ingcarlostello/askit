"""The cost of an LLM call: integer micro-USD at the price of its moment."""

from datetime import UTC, datetime, timedelta, timezone

import pytest

from askit_api.llm.base import LlmCompletion
from askit_api.llm.pricing import PEAK_PRICES, call_cost_micro_usd, is_peak

FLASH = PEAK_PRICES["deepseek-flash"]
# 2026-11-03 is a Tuesday; 2026-11-07, a Saturday.
TUESDAY = datetime(2026, 11, 3, tzinfo=UTC)


def at(hour: int, minute: int = 0, second: int = 0, *, day: datetime = TUESDAY) -> datetime:
    return day.replace(hour=hour, minute=minute, second=second)


@pytest.mark.parametrize(
    ("moment", "peak"),
    [
        (at(0, 59, 59), False),
        (at(1), True),
        (at(3, 59, 59), True),
        (at(4), False),
        (at(5, 59, 59), False),
        (at(6), True),
        (at(9, 59, 59), True),
        (at(10), False),
        (at(2, day=datetime(2026, 11, 7, tzinfo=UTC)), False),
        # 21:00 on Monday in Bogotá is 02:00 on Tuesday in UTC.
        (datetime(2026, 11, 2, 21, tzinfo=timezone(timedelta(hours=-5))), True),
    ],
)
def test_peak_hours_are_weekday_mornings_in_utc(moment: datetime, peak: bool) -> None:
    assert is_peak(moment) is peak


def completion(*, input_tokens: int, cached: int, output_tokens: int) -> LlmCompletion:
    return LlmCompletion(
        content="{}",
        model="deepseek-flash",
        finish_reason="stop",
        input_tokens=input_tokens,
        cached_input_tokens=cached,
        output_tokens=output_tokens,
        latency_ms=1,
    )


def test_prices_cached_input_lower_and_rounds_up() -> None:
    call = completion(input_tokens=1300, cached=1024, output_tokens=120)

    # 276 * 0.30 + 1024 * 0.006 + 120 * 1.20 = 232.944 micro-USD at peak.
    assert call_cost_micro_usd(call, FLASH, at(2)) == 233


def test_costs_half_off_peak() -> None:
    call = completion(input_tokens=1300, cached=1024, output_tokens=120)

    assert call_cost_micro_usd(call, FLASH, at(5)) == 117


def test_a_call_with_no_tokens_costs_nothing() -> None:
    call = completion(input_tokens=0, cached=0, output_tokens=0)

    assert call_cost_micro_usd(call, FLASH, at(2)) == 0
