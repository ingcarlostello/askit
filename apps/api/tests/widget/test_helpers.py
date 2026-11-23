"""What an owner can type as an allowed site, and the origin it becomes (plan,
8.3). The origin goes into the embed page's Content-Security-Policy, so
anything that isn't plainly a website is refused."""

import pytest

from askit_api.widget.helpers import allowed_origin


@pytest.mark.parametrize(
    ("typed", "origin"),
    [
        ("laterraza.co", "https://laterraza.co"),
        ("www.laterraza.co", "https://www.laterraza.co"),
        ("  LaTerraza.CO  ", "https://laterraza.co"),
        ("https://laterraza.co/carta?mesa=4#arriba", "https://laterraza.co"),
        ("https://laterraza.co:443", "https://laterraza.co"),
        ("laterraza.co.", "https://laterraza.co"),
        ("tienda.mi-negocio.com.co", "https://tienda.mi-negocio.com.co"),
        ("café.example", "https://xn--caf-dma.example"),
    ],
)
def test_a_site_becomes_its_https_origin(typed: str, origin: str) -> None:
    assert allowed_origin(typed, allow_local=False) == origin


@pytest.mark.parametrize(
    "typed",
    [
        "",
        "laterraza",
        "http://laterraza.co",
        "ftp://laterraza.co",
        "https://laterraza.co:8443",
        "https://dueño:clave@laterraza.co",
        "*.laterraza.co",
        "laterraza.co https://otro.example",
        "laterraza.co;",
        "-laterraza.co",
        "laterraza-.co",
        "la_terraza.co",
        "laterraza.123",
        "203.0.113.7",
        "[2001:db8::1]",
        "localhost",
        "http://localhost:5500",
        "a" * 64 + ".co",
        ("a" * 60 + ".") * 5 + "co",
    ],
)
def test_anything_else_is_refused(typed: str) -> None:
    assert allowed_origin(typed, allow_local=False) is None


@pytest.mark.parametrize(
    ("typed", "origin"),
    [
        ("http://localhost:5500", "http://localhost:5500"),
        ("http://127.0.0.1:5500/index.html", "http://127.0.0.1:5500"),
        ("localhost:5500", "http://localhost:5500"),
        ("laterraza.co", "https://laterraza.co"),
    ],
)
def test_a_local_site_is_allowed_only_for_development(typed: str, origin: str) -> None:
    assert allowed_origin(typed, allow_local=True) == origin


def test_a_local_site_still_cannot_carry_credentials() -> None:
    assert allowed_origin("http://dev:clave@localhost:5500", allow_local=True) is None
