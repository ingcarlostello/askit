"""The waitlist's launch email (plan, 7k): one email, in the language each
person signed up in, the day the demo opens. Texts approved on 2026-11-12."""

from dataclasses import dataclass
from html import escape
from typing import Final

from askit_api.core.i18n import Locale

# The email only goes out from production, so it always points there.
SITE_URL: Final = "https://askit.site"

# Email clients don't read CSS variables: the light design tokens' values
# (apps/web globals.css), inline.
BACKGROUND_COLOR: Final = "#ffffff"
TEXT_COLOR: Final = "#1c1c1c"
MUTED_COLOR: Final = "#5e5e5e"
SEPARATOR_COLOR: Final = "#e8e8e8"
BUTTON_COLOR: Final = "#000000"
BUTTON_TEXT_COLOR: Final = "#ffffff"
FONT_STACK: Final = (
    "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
)


@dataclass(frozen=True)
class LaunchEmailTexts:
    subject: str
    # With {name}.
    greeting: str
    # Before the button.
    paragraphs: tuple[str, ...]
    button: str
    # With {per_day}.
    after_button: str
    signature: str
    footer: str


LAUNCH_EMAIL: Final[dict[Locale, LaunchEmailTexts]] = {
    "es": LaunchEmailTexts(
        subject="La demo de Askit ya está abierta",
        greeting="Hola, {name}:",
        paragraphs=(
            "Te inscribiste en la lista de espera de Askit y te prometimos un solo correo,"
            " el día que abriera la demo. Hoy es ese día.",
            "En la demo le preguntas a La Terraza, un restaurante ficticio, y su asistente"
            " responde solo con los documentos del restaurante: te muestra de qué pasaje"
            " sale cada respuesta y te avisa cuando algo no está.",
        ),
        button="Probar la demo",
        after_button="Es gratis: creas una cuenta con tu correo y tienes {per_day}"
        " preguntas al día.",
        signature="Carlos, de Askit",
        footer="Recibes este correo porque te uniste a la lista de espera de Askit."
        " Es el único que te enviaremos. Si quieres que borremos tus datos,"
        " responde a este correo.",
    ),
    "en": LaunchEmailTexts(
        subject="The Askit demo is open",
        greeting="Hi {name},",
        paragraphs=(
            "You joined the Askit waitlist, and we promised you a single email, the day"
            " the demo opened. Today is that day.",
            "In the demo you ask La Terraza, a fictional restaurant, and its assistant"
            " answers only from the restaurant's documents: it shows you the passage"
            " behind each answer and tells you when something isn't there.",
        ),
        button="Try the demo",
        after_button="It's free: you create an account with your email and get"
        " {per_day} questions a day.",
        signature="Carlos, from Askit",
        footer="You're getting this email because you joined the Askit waitlist."
        " It's the only one we'll send. If you want us to delete your data,"
        " reply to this email.",
    ),
}


@dataclass(frozen=True)
class RenderedEmail:
    subject: str
    text: str
    html: str


def demo_url(locale: Locale) -> str:
    return f"{SITE_URL}/{locale}/demo"


def render_launch_email(locale: Locale, *, name: str, questions_per_day: int) -> RenderedEmail:
    """The email in plain text and in HTML. The name is the person's own
    input, so the HTML escapes it, like every other text."""
    texts = LAUNCH_EMAIL[locale]
    greeting = texts.greeting.format(name=name)
    after_button = texts.after_button.format(per_day=questions_per_day)
    url = demo_url(locale)
    text = "\n\n".join(
        [
            greeting,
            *texts.paragraphs,
            f"{texts.button}: {url}",
            after_button,
            texts.signature,
            f"--\n{texts.footer}",
        ]
    )
    return RenderedEmail(
        subject=texts.subject,
        text=text,
        html=_html(locale, texts, greeting=greeting, after_button=after_button, url=url),
    )


def _html(
    locale: Locale, texts: LaunchEmailTexts, *, greeting: str, after_button: str, url: str
) -> str:
    paragraph = 'style="margin: 0 0 16px;"'
    body = "".join(
        [
            f"<p {paragraph}>{escape(greeting)}</p>",
            *(f"<p {paragraph}>{escape(text)}</p>" for text in texts.paragraphs),
            '<p style="margin: 24px 0;">'
            f'<a href="{escape(url)}" style="display: inline-block; padding: 12px 24px;'
            f" border-radius: 9999px; background: {BUTTON_COLOR}; color: {BUTTON_TEXT_COLOR};"
            f' text-decoration: none; font-weight: 500;">{escape(texts.button)}</a></p>',
            f"<p {paragraph}>{escape(after_button)}</p>",
            f'<p style="margin: 0 0 32px;">{escape(texts.signature)}</p>',
            f'<p style="margin: 0; padding-top: 16px; border-top: 1px solid {SEPARATOR_COLOR};'
            f' font-size: 13px; line-height: 1.5; color: {MUTED_COLOR};">'
            f"{escape(texts.footer)}</p>",
        ]
    )
    return (
        f'<!doctype html><html lang="{locale}"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{escape(texts.subject)}</title></head>"
        f'<body style="margin: 0; padding: 0; background: {BACKGROUND_COLOR};">'
        f'<div style="max-width: 560px; margin: 0 auto; padding: 32px 24px;'
        f" font-family: {FONT_STACK}; font-size: 16px; line-height: 1.6;"
        f' color: {TEXT_COLOR};">{body}</div></body></html>'
    )
