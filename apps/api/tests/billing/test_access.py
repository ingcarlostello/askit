"""An account's access in time (plan, 8.4 and 10.3; ADR 0010), at the edges:
the period's last instant, the grace's and the data's (rules, 14)."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest

from askit_api.billing.helpers import AccountAccess, SubscriptionCopy, account_access
from askit_api.limits.helpers import Period

START = datetime(2026, 11, 24, 10, 0, tzinfo=UTC)
END = datetime(2026, 12, 24, 10, 0, tzinfo=UTC)
POLAR_PERIOD = Period(START, END)
NOVEMBER = Period(datetime(2026, 11, 1, tzinfo=UTC), datetime(2026, 12, 1, tzinfo=UTC))
NOW = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)
TICK = timedelta(microseconds=1)
ACTIVE = SubscriptionCopy(
    id=UUID("1027c4d1-c386-4bc4-8d61-3e30d8f16adf"),
    user_id="user_buyer",
    customer_id=UUID("7ce42c82-1807-4e8c-b5bf-992dc9e9c616"),
    product_id=UUID("0b9e2c4a-6f1d-4e8b-9a7c-3d5f1e2a4b6c"),
    status="active",
    current_period_start=START,
    current_period_end=END,
    cancel_at_period_end=False,
    canceled_at=None,
    ends_at=None,
    ended_at=None,
    past_due_at=None,
    modified_at=START,
)


def access(
    subscription: SubscriptionCopy | None = ACTIVE,
    *,
    now: datetime = NOW,
    checkout_started_at: datetime | None = None,
    is_comp: bool = False,
) -> AccountAccess:
    return account_access(
        is_comp=is_comp,
        subscription=subscription,
        checkout_started_at=checkout_started_at,
        now=now,
    )


def test_comp_is_open_and_counts_by_the_calendar_month() -> None:
    assert access(None, is_comp=True) == AccountAccess(
        "open", NOVEMBER, period_kind="calendar_month"
    )


def test_comp_is_open_whatever_its_subscription_says() -> None:
    ended = replace(ACTIVE, status="canceled", ended_at=START)

    assert access(ended, is_comp=True).state == "open"


def test_without_a_subscription_theres_no_access() -> None:
    assert access(None) == AccountAccess("none", NOVEMBER, period_kind="calendar_month")


def test_an_active_subscription_is_open_and_counts_by_polars_period() -> None:
    assert access() == AccountAccess("open", POLAR_PERIOD, period_kind="billing_cycle")
    assert not access().ends_with_its_period


def test_a_renewal_that_hasnt_arrived_yet_counts_from_where_polars_next_period_starts() -> None:
    assert access(now=END - TICK).period == POLAR_PERIOD
    assert access(now=END).period == Period(END, END + (END - START))
    assert access(now=END).state == "open"


def test_a_canceled_plan_stays_open_until_its_period_ends() -> None:
    canceling = replace(ACTIVE, cancel_at_period_end=True, canceled_at=NOW, ends_at=END)

    assert access(canceling, now=END - TICK).state == "open"
    # Its end passed before the webhook said so: the plan ended at that end.
    ended = access(canceling, now=END)
    assert (ended.state, ended.data_kept_until) == ("limited", END + timedelta(days=30))


def test_a_canceled_plan_already_says_until_when_its_data_will_be_kept() -> None:
    canceling = replace(ACTIVE, cancel_at_period_end=True, canceled_at=NOW, ends_at=END)

    assert access(canceling) == AccountAccess(
        "open", POLAR_PERIOD, data_kept_until=END + timedelta(days=30)
    )
    # No period follows this one (Usage, plan 8.6).
    assert access(canceling).ends_with_its_period
    # Kept again in Polar's portal: no end, so no date.
    assert (
        access(replace(canceling, cancel_at_period_end=False, ends_at=None)).data_kept_until is None
    )


def test_an_ended_plan_is_limited_while_its_data_is_kept_then_like_never_paid() -> None:
    ended = replace(ACTIVE, status="canceled", ended_at=NOW, canceled_at=NOW, ends_at=NOW)
    kept_until = NOW + timedelta(days=30)

    assert access(ended, now=kept_until - TICK).state == "limited"
    assert access(ended, now=kept_until - TICK).data_kept_until == kept_until
    assert access(ended, now=kept_until).state == "none"


def test_a_failed_renewal_stays_open_for_its_seven_days_of_grace() -> None:
    failed_at = datetime(2026, 12, 24, 10, 5, tzinfo=UTC)
    past_due = replace(
        ACTIVE,
        status="past_due",
        current_period_start=END,
        current_period_end=datetime(2027, 1, 24, 10, 0, tzinfo=UTC),
        past_due_at=failed_at,
    )
    grace_ends_at = failed_at + timedelta(days=7)

    assert access(past_due, now=grace_ends_at - TICK).state == "open"
    assert access(past_due, now=grace_ends_at).state == "limited"
    assert access(past_due, now=grace_ends_at).grace_ends_at == grace_ends_at


def test_a_failed_renewal_without_its_date_counts_the_grace_from_its_period() -> None:
    past_due = replace(ACTIVE, status="past_due", past_due_at=None)

    assert access(past_due).grace_ends_at == START + timedelta(days=7)


@pytest.mark.parametrize(
    ("status", "state"),
    [
        ("trialing", "open"),
        ("incomplete", "pending"),
        ("incomplete_expired", "none"),
        ("unpaid", "limited"),
        ("paused", "limited"),
    ],
)
def test_polars_other_statuses(status: str, state: str) -> None:
    assert access(replace(ACTIVE, status=status)).state == state


def test_a_checkout_started_in_the_last_hour_is_a_payment_on_its_way() -> None:
    started_at = NOW - timedelta(minutes=59)

    assert access(None, checkout_started_at=started_at).state == "pending"
    assert access(None, checkout_started_at=NOW - timedelta(hours=1)).state == "none"


def test_a_new_checkout_after_an_ended_plan_waits_and_keeps_its_data_date() -> None:
    ended = replace(ACTIVE, status="canceled", ended_at=START, ends_at=START, canceled_at=START)

    waiting = access(ended, checkout_started_at=NOW - timedelta(minutes=5))

    assert waiting.state == "pending"
    assert waiting.data_kept_until == START + timedelta(days=30)


def test_a_checkout_older_than_the_subscription_it_made_waits_for_nothing() -> None:
    assert access(checkout_started_at=START - timedelta(minutes=1), now=START).state == "open"
