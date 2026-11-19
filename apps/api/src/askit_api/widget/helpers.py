import re
from typing import Final
from urllib.parse import urlsplit

from askit_api.widget.constants import HOST_MAX_LENGTH, LOCAL_HOSTS

# A DNS label: letters, digits and inner hyphens, at most 63 characters.
_LABEL: Final = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
_HTTPS_PORT: Final = 443


def allowed_origin(typed: str, *, allow_local: bool) -> str | None:
    """The origin a widget may show on, from a domain or an address the owner
    typed: "https://<host>", with the path and the rest dropped. None for
    anything that isn't plainly a website, since the origin goes into a
    header (plan, 8.3). With `allow_local`, for development only, also
    http://localhost or http://127.0.0.1, with any port."""
    text = typed.strip()
    if not text or any(char.isspace() for char in text):
        return None
    has_scheme = "://" in text
    try:
        parts = urlsplit(text if has_scheme else f"https://{text}")
        port = parts.port
    except ValueError:
        return None
    if parts.username is not None or parts.password is not None:
        return None
    host = (parts.hostname or "").removesuffix(".")
    if allow_local and host in LOCAL_HOSTS:
        scheme = parts.scheme if has_scheme else "http"
        if scheme not in ("http", "https"):
            return None
        return f"{scheme}://{host}" + ("" if port is None else f":{port}")
    if parts.scheme != "https" or port not in (None, _HTTPS_PORT):
        return None
    name = _dns_name(host)
    return None if name is None else f"https://{name}"


def _dns_name(host: str) -> str | None:
    """`host` as an ASCII DNS name of two labels or more whose last isn't a
    number, so an IP address never passes; None otherwise."""
    try:
        name = host.encode("idna").decode("ascii")
    except UnicodeError:
        return None
    labels = name.split(".")
    is_name = (
        len(name) <= HOST_MAX_LENGTH
        and len(labels) >= 2
        and all(_LABEL.fullmatch(label) for label in labels)
        and not labels[-1].isdigit()
    )
    return name if is_name else None
