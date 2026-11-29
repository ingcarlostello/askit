from pydantic import BaseModel, ConfigDict

from askit_api.billing.schemas import CardShadow, Theme
from askit_api.core.i18n import Locale
from askit_api.core.time_zones import TimeZoneName


class AccountOut(BaseModel):
    """The account's own settings (design 2j). `locale` is empty until the
    account first opens its dashboard or picks one in Account; an empty
    `time_zone` is automatic, the browser's."""

    locale: Locale | None
    time_zone: str | None
    theme: Theme
    card_shadow: CardShadow


class PreferencesIn(BaseModel):
    """Account's settings, sent whole on each change. `time_zone` is an IANA
    name, or null for automatic."""

    model_config = ConfigDict(extra="forbid")

    locale: Locale
    time_zone: TimeZoneName | None
    theme: Theme
    card_shadow: CardShadow
