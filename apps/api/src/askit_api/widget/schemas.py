"""What the owner sets in the Widget & link section (design 2f), and what the
dashboard gets back. Every check of a field raises on that field, so a 422
names it, never the rejected text (core.errors)."""

from typing import Annotated, Self

from pydantic import AfterValidator, BaseModel, ConfigDict, StringConstraints, model_validator

from askit_api.channels.constants import MAX_ALLOWED_ORIGINS, WidgetPosition
from askit_api.widget.constants import ALLOWED_ORIGIN_INPUT_MAX_CHARS


def _sites(sites: list[str]) -> list[str]:
    if len(sites) > MAX_ALLOWED_ORIGINS:
        raise ValueError(f"more than {MAX_ALLOWED_ORIGINS} sites")
    if any(len(site) > ALLOWED_ORIGIN_INPUT_MAX_CHARS for site in sites):
        raise ValueError("a site too long")
    return sites


# #rrggbb in either case, kept in lowercase.
type WidgetColor = Annotated[str, StringConstraints(pattern=r"^#[0-9a-fA-F]{6}$", to_lower=True)]
# Domains or addresses as the owner typed them, at most 20: the service keeps
# each one as its origin.
type TypedSites = Annotated[list[str], AfterValidator(_sites)]


class WidgetSettingsIn(BaseModel):
    """Everything the widget's form saves at once."""

    model_config = ConfigDict(extra="forbid")

    enabled: bool
    color: WidgetColor
    position: WidgetPosition
    allowed_origins: TypedSites


class LinkSettingsIn(BaseModel):
    """A change to the public link: its address, its switch, or both."""

    model_config = ConfigDict(extra="forbid")

    # askit.site/c/<address>: 3 to 40 lowercase letters, digits and inner
    # dashes. Set once; after that, only support changes it.
    address: str | None = None
    enabled: bool | None = None

    @model_validator(mode="after")
    def check_something_changes(self) -> Self:
        if self.address is None and self.enabled is None:
            raise ValueError("nothing to change")
        return self


class LinkSettingsOut(BaseModel):
    # Null until the owner chooses it.
    address: str | None
    enabled: bool


class WidgetSettingsOut(BaseModel):
    enabled: bool
    # #rrggbb, in lowercase.
    color: str
    position: WidgetPosition
    # Where the widget may show, as origins: https://<host>.
    allowed_origins: list[str]


class WidgetAndLinkOut(BaseModel):
    """The Widget & link section (plan, 8.3)."""

    # The snippet's data-key. It never changes.
    public_key: str
    # The logo's address is /logos/<public_key>?v=<logo_version>; null without
    # a logo.
    logo_version: str | None
    # Nothing is published before the business has a name.
    has_name: bool
    # A demo business has neither a link nor a widget.
    is_demo: bool
    link: LinkSettingsOut
    widget: WidgetSettingsOut
