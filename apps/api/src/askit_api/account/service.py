from dataclasses import asdict

from askit_api.account.schemas import AccountOut, PreferencesIn
from askit_api.billing.helpers import AccountPreferences
from askit_api.billing.service import BillingService


class AccountService:
    """Account (plan, 8.7). The account's settings live on billing's accounts
    row, so they're read and kept through billing's service (rules, 16)."""

    def __init__(self, billing: BillingService) -> None:
        self._billing = billing

    async def account(self, user_id: str) -> AccountOut:
        return _account_out(await self._billing.preferences(user_id))

    async def save_preferences(self, user_id: str, preferences: PreferencesIn) -> AccountOut:
        saved = AccountPreferences(
            locale=preferences.locale,
            time_zone=preferences.time_zone,
            theme=preferences.theme,
            card_shadow=preferences.card_shadow,
        )
        await self._billing.save_preferences(user_id, saved)
        return _account_out(saved)


def _account_out(preferences: AccountPreferences) -> AccountOut:
    return AccountOut(**asdict(preferences))
