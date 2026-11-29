"""The shell every email from Askit shares (plans 7k and 8.6): plain text and
a plain HTML with no images or tracking, every text escaped, in one order:
the greeting, paragraphs, the button, more paragraphs, the signature and the
footer."""

from dataclasses import dataclass
from html import escape
from typing import Final

from askit_api.core.i18n import Locale

# The emails only go out from production, so they always point there.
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
PARAGRAPH_STYLE: Final = 'style="margin: 0 0 16px;"'


@dataclass(frozen=True)
class EmailContent:
    """An email's texts, already in its language, in the order they show."""

    locale: Locale
    subject: str
    greeting: str
    before_button: tuple[str, ...]
    button: str
    url: str
    after_button: tuple[str, ...]
    signature: str
    footer: str


@dataclass(frozen=True)
class RenderedEmail:
    subject: str
    text: str
    html: str


def render_email(content: EmailContent) -> RenderedEmail:
    text = "\n\n".join(
        [
            content.greeting,
            *content.before_button,
            f"{content.button}: {content.url}",
            *content.after_button,
            content.signature,
            f"--\n{content.footer}",
        ]
    )
    return RenderedEmail(subject=content.subject, text=text, html=_html(content))


def _html(content: EmailContent) -> str:
    body = "".join(
        [
            _paragraph(content.greeting),
            *(_paragraph(text) for text in content.before_button),
            '<p style="margin: 24px 0;">'
            f'<a href="{escape(content.url)}" style="display: inline-block; padding: 12px 24px;'
            f" border-radius: 9999px; background: {BUTTON_COLOR}; color: {BUTTON_TEXT_COLOR};"
            f' text-decoration: none; font-weight: 500;">{escape(content.button)}</a></p>',
            *(_paragraph(text) for text in content.after_button),
            f'<p style="margin: 0 0 32px;">{escape(content.signature)}</p>',
            f'<p style="margin: 0; padding-top: 16px; border-top: 1px solid {SEPARATOR_COLOR};'
            f' font-size: 13px; line-height: 1.5; color: {MUTED_COLOR};">'
            f"{escape(content.footer)}</p>",
        ]
    )
    return (
        f'<!doctype html><html lang="{content.locale}"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{escape(content.subject)}</title></head>"
        f'<body style="margin: 0; padding: 0; background: {BACKGROUND_COLOR};">'
        f'<div style="max-width: 560px; margin: 0 auto; padding: 32px 24px;'
        f" font-family: {FONT_STACK}; font-size: 16px; line-height: 1.6;"
        f' color: {TEXT_COLOR};">{body}</div></body></html>'
    )


def _paragraph(text: str) -> str:
    return f"<p {PARAGRAPH_STYLE}>{escape(text)}</p>"
