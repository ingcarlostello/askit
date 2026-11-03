import hmac
import ipaddress
from typing import Annotated

from fastapi import Depends, Header

from askit_api.core.config import Settings, get_settings
from askit_api.core.errors import UnauthorizedError


async def require_internal_caller(
    settings: Annotated[Settings, Depends(get_settings)],
    x_internal_secret: Annotated[str | None, Header()] = None,
) -> None:
    """Guards endpoints that only our web server calls (server-to-server), such
    as the waitlist: the secret never reaches a browser."""
    expected = settings.internal_api_secret.get_secret_value().encode()
    if x_internal_secret is None or not hmac.compare_digest(x_internal_secret.encode(), expected):
        raise UnauthorizedError()


def get_client_ip(x_client_ip: Annotated[str | None, Header()] = None) -> str | None:
    """The visitor's IP as forwarded by our web server.

    Only trust it on endpoints that also depend on `require_internal_caller`:
    anyone else could send any value in this header.
    """
    if x_client_ip is None:
        return None
    try:
        return str(ipaddress.ip_address(x_client_ip.strip()))
    except ValueError:
        return None
