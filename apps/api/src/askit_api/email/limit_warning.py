"""The 80 % and 100 % warnings (plan, 8.6b): information only, with a button to
Usage, in the account's language. Texts approved on 2026-11-28 (Spanish; the
English is its translation). The reset is a date in UTC until Account stores
a time zone (8.7)."""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Final

from askit_api.core.i18n import Locale
from askit_api.email.shell import SITE_URL, EmailContent, RenderedEmail, render_email
from askit_api.limits.helpers import LimitLevel, near_limit_threshold


@dataclass(frozen=True)
class LevelTexts:
    # With {limit}.
    subject: str
    # With {threshold} and {limit}.
    opening: str
    # With {limit} and {date}: a period that a new one follows…
    until_reset: str
    # …or the last one of a plan canceled for its end.
    until_plan_ends: str
    # After them, only at 100 %.
    meanwhile: str | None


@dataclass(frozen=True)
class LimitWarningTexts:
    greeting: str
    near: LevelTexts
    reached: LevelTexts
    button: str
    signature: str
    footer: str
    # With {day} and {month}.
    day_format: str
    months: tuple[str, ...]


LIMIT_WARNING: Final[dict[Locale, LimitWarningTexts]] = {
    "es": LimitWarningTexts(
        greeting="Hola:",
        near=LevelTexts(
            subject="Tus clientes ya hicieron el 80 % de las preguntas de este periodo",
            opening="Tus clientes ya le hicieron a tu asistente {threshold} de las {limit}"
            " preguntas que incluye tu plan en este periodo.",
            until_reset="Si llegan a {limit} antes del {date} (UTC), tu enlace y tu widget"
            " dejarán de responder y mostrarán «El chat no está disponible en este momento»"
            " hasta esa fecha. Ese día el conteo vuelve a cero y tu asistente responde de"
            " nuevo solo.",
            until_plan_ends="Si llegan a {limit} antes del {date} (UTC), tu enlace y tu widget"
            " dejarán de responder y mostrarán «El chat no está disponible en este momento»"
            " hasta esa fecha, cuando termina tu plan. Si quieres seguir, puedes mantenerlo"
            " en Facturación.",
            meanwhile=None,
        ),
        reached=LevelTexts(
            subject="Tu asistente llegó a las {limit} preguntas de este periodo",
            opening="Tus clientes ya le hicieron a tu asistente las {limit} preguntas que"
            " incluye tu plan en este periodo.",
            until_reset="Hasta el {date} (UTC), tu enlace y tu widget muestran «El chat no"
            " está disponible en este momento», sin tu canal de contacto. Ese día el conteo"
            " vuelve a cero y tu asistente responde de nuevo solo.",
            until_plan_ends="Hasta el {date} (UTC), cuando termina tu plan, tu enlace y tu"
            " widget muestran «El chat no está disponible en este momento», sin tu canal de"
            " contacto. Si quieres seguir, puedes mantenerlo en Facturación.",
            meanwhile="Mientras tanto tu panel sigue abierto: puedes revisar tus"
            " conversaciones, mejorar tus documentos y usar Probar mi bot.",
        ),
        button="Ver el uso",
        signature="Carlos, de Askit",
        footer="Recibes este correo porque tienes el plan Pro de Askit. Solo te escribimos"
        " al llegar al 80 % y al 100 % de las preguntas de cada periodo.",
        day_format="{day} de {month}",
        months=(
            "enero",
            "febrero",
            "marzo",
            "abril",
            "mayo",
            "junio",
            "julio",
            "agosto",
            "septiembre",
            "octubre",
            "noviembre",
            "diciembre",
        ),
    ),
    "en": LimitWarningTexts(
        greeting="Hi,",
        near=LevelTexts(
            subject="Your customers have asked 80% of this period's questions",
            opening="Your customers have asked your assistant {threshold} of the {limit}"
            " questions your plan includes this period.",
            until_reset="If they reach {limit} before {date} (UTC), your link and your widget"
            " will stop answering and show “Chat isn’t available right now” until that date."
            " On that day the count goes back to zero and your assistant answers again on"
            " its own.",
            until_plan_ends="If they reach {limit} before {date} (UTC), your link and your"
            " widget will stop answering and show “Chat isn’t available right now” until"
            " that date, when your plan ends. If you want to keep going, you can keep it in"
            " Billing.",
            meanwhile=None,
        ),
        reached=LevelTexts(
            subject="Your assistant reached its {limit} questions for this period",
            opening="Your customers have asked your assistant all {limit} questions your"
            " plan includes this period.",
            until_reset="Until {date} (UTC), your link and your widget show “Chat isn’t"
            " available right now”, without your contact channel. On that day the count"
            " goes back to zero and your assistant answers again on its own.",
            until_plan_ends="Until {date} (UTC), when your plan ends, your link and your"
            " widget show “Chat isn’t available right now”, without your contact channel."
            " If you want to keep going, you can keep it in Billing.",
            meanwhile="Meanwhile your dashboard stays open: you can review your"
            " conversations, improve your documents and use Test my bot.",
        ),
        button="See usage",
        signature="Carlos, from Askit",
        footer="You're getting this email because you have Askit's Pro plan. We only write"
        " when you reach 80% and 100% of each period's questions.",
        day_format="{month} {day}",
        months=(
            "January",
            "February",
            "March",
            "April",
            "May",
            "June",
            "July",
            "August",
            "September",
            "October",
            "November",
            "December",
        ),
    ),
}


@dataclass(frozen=True)
class PeriodEnd:
    """When the period ends, and whether a new one follows it."""

    at: datetime
    renews: bool


def usage_url(locale: Locale) -> str:
    return f"{SITE_URL}/{locale}/usage"


def render_limit_warning(
    locale: Locale, level: LimitLevel, *, limit: int, period_end: PeriodEnd
) -> RenderedEmail:
    texts = LIMIT_WARNING[locale]
    level_texts = texts.near if level == "near" else texts.reached
    values = {
        "limit": format_count(limit, locale),
        "threshold": format_count(near_limit_threshold(limit), locale),
        "date": format_day(period_end.at, texts),
    }
    until = level_texts.until_reset if period_end.renews else level_texts.until_plan_ends
    paragraphs = [level_texts.opening.format(**values), until.format(**values)]
    if level_texts.meanwhile is not None:
        paragraphs.append(level_texts.meanwhile)
    return render_email(
        EmailContent(
            locale=locale,
            subject=level_texts.subject.format(**values),
            greeting=texts.greeting,
            before_button=tuple(paragraphs),
            button=texts.button,
            url=usage_url(locale),
            after_button=(),
            signature=texts.signature,
            footer=texts.footer,
        )
    )


def format_count(count: int, locale: Locale) -> str:
    """As the web's Intl shows it: 2,000 in English; 2000 in Spanish, which
    groups only from five digits, with a point (20.000)."""
    if locale == "en":
        return f"{count:,}"
    return str(count) if count < 10_000 else f"{count:,}".replace(",", ".")


def format_day(at: datetime, texts: LimitWarningTexts) -> str:
    """The day in UTC: «1 de diciembre», "December 1"."""
    day = at.astimezone(UTC)
    return texts.day_format.format(day=day.day, month=texts.months[day.month - 1])
