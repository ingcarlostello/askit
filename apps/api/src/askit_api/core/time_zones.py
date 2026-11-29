"""The owner's time zone, as the web sends it (plan, 8.6): an IANA name, such
as America/Bogota, from tzdata, so every host knows the same zones. An unknown
name is a 422 VALIDATION_ERROR, never a 500. Account keeps one (8.7)."""

from functools import cache
from typing import Annotated, Final
from zoneinfo import ZoneInfo, available_timezones

from fastapi import Query
from pydantic import AfterValidator, StringConstraints

# The longest IANA name is about 30 characters.
TIME_ZONE_MAX_LENGTH: Final = 64


@cache
def _known_names() -> frozenset[str]:
    return frozenset(available_timezones())


def is_time_zone(name: str) -> bool:
    return name in _known_names()


def _known_time_zone(name: str) -> str:
    if not is_time_zone(name):
        # Pydantic reports it under the parameter's name, never its value.
        raise ValueError("unknown time zone")
    return name


def zone(name: str) -> ZoneInfo:
    """The zone of a name `TimeZoneQuery` accepted."""
    return ZoneInfo(name)


# A body field: the zone the account picks in Account (8.7).
TimeZoneName = Annotated[
    str,
    StringConstraints(max_length=TIME_ZONE_MAX_LENGTH),
    AfterValidator(_known_time_zone),
]

# A query parameter `tz`: the zone the dashboard's days are counted in.
TimeZoneQuery = Annotated[
    str,
    AfterValidator(_known_time_zone),
    Query(alias="tz", max_length=TIME_ZONE_MAX_LENGTH),
]
