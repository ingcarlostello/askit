"""The 80 % and 100 % warnings in both languages (rules, 12 and 18), with the
texts approved on 2026-11-28."""

from datetime import UTC, datetime
from html import escape

import pytest

from askit_api.core.i18n import Locale
from askit_api.email.limit_warning import (
    LIMIT_WARNING,
    PeriodEnd,
    format_count,
    render_limit_warning,
)
from askit_api.limits.helpers import LimitLevel

# A comp account's month: it ends at 00:00 UTC on Dec 1.
DECEMBER_1 = PeriodEnd(at=datetime(2026, 12, 1, tzinfo=UTC), renews=True)


def test_the_80_percent_in_spanish_reads_as_approved() -> None:
    email = render_limit_warning("es", "near", limit=2000, period_end=DECEMBER_1)

    assert email.subject == "Tus clientes ya hicieron el 80 % de las preguntas de este periodo"
    assert email.text == (
        "Hola:\n\n"
        "Tus clientes ya le hicieron a tu asistente 1600 de las 2000 preguntas que incluye tu"
        " plan en este periodo.\n\n"
        "Si llegan a 2000 antes del 1 de diciembre (UTC), tu enlace y tu widget dejarán de"
        " responder y mostrarán «El chat no está disponible en este momento» hasta esa fecha."
        " Ese día el conteo vuelve a cero y tu asistente responde de nuevo solo.\n\n"
        "Ver el uso: https://askit.site/es/usage\n\n"
        "Carlos, de Askit\n\n"
        "--\nRecibes este correo porque tienes el plan Pro de Askit. Solo te escribimos al"
        " llegar al 80 % y al 100 % de las preguntas de cada periodo."
    )


def test_the_100_percent_in_english_says_what_still_works() -> None:
    email = render_limit_warning("en", "reached", limit=2000, period_end=DECEMBER_1)

    assert email.subject == "Your assistant reached its 2,000 questions for this period"
    assert "all 2,000 questions your plan includes this period." in email.text
    assert "Until December 1 (UTC), your link and your widget show" in email.text
    assert "use Test my bot." in email.text
    assert "See usage: https://askit.site/en/usage" in email.text


@pytest.mark.parametrize(
    ("locale", "level", "ending"),
    [
        ("es", "near", "hasta esa fecha, cuando termina tu plan."),
        ("es", "reached", "Hasta el 23 de diciembre (UTC), cuando termina tu plan,"),
        ("en", "near", "until that date, when your plan ends."),
        ("en", "reached", "Until December 23 (UTC), when your plan ends,"),
    ],
)
def test_a_plan_that_ends_with_its_period_never_promises_a_reset(
    locale: Locale, level: LimitLevel, ending: str
) -> None:
    period_end = PeriodEnd(at=datetime(2026, 12, 23, 15, 42, tzinfo=UTC), renews=False)

    email = render_limit_warning(locale, level, limit=2000, period_end=period_end)

    assert ending in email.text
    assert ("Facturación" if locale == "es" else "Billing") in email.text
    assert "vuelve a cero" not in email.text
    assert "back to zero" not in email.text


@pytest.mark.parametrize("locale", ["es", "en"])
@pytest.mark.parametrize("level", ["near", "reached"])
def test_has_no_images_links_only_usage_and_escapes_its_texts(
    locale: Locale, level: LimitLevel
) -> None:
    email = render_limit_warning(locale, level, limit=2000, period_end=DECEMBER_1)

    assert "<img" not in email.html
    assert email.html.count("href=") == 1
    assert f'href="https://askit.site/{locale}/usage"' in email.html
    assert f'<html lang="{locale}">' in email.html
    assert escape(LIMIT_WARNING[locale].footer) in email.html


@pytest.mark.parametrize(
    ("count", "locale", "shown"),
    [
        (2000, "en", "2,000"),
        (2000, "es", "2000"),
        (20000, "es", "20.000"),
        (5, "es", "5"),
    ],
)
def test_counts_read_as_the_web_shows_them(count: int, locale: Locale, shown: str) -> None:
    assert format_count(count, locale) == shown
