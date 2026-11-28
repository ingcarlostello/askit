"""The waitlist's launch email (plan, 7k): one email, in the language each
person signed up in, the day the demo opens. Texts approved on 2026-11-12."""

from dataclasses import dataclass
from typing import Final

from askit_api.core.i18n import Locale
from askit_api.email.shell import SITE_URL, EmailContent, RenderedEmail, render_email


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


def demo_url(locale: Locale) -> str:
    return f"{SITE_URL}/{locale}/demo"


def render_launch_email(locale: Locale, *, name: str, questions_per_day: int) -> RenderedEmail:
    """The email in plain text and in HTML. The name is the person's own
    input, so the HTML escapes it, like every other text."""
    texts = LAUNCH_EMAIL[locale]
    return render_email(
        EmailContent(
            locale=locale,
            subject=texts.subject,
            greeting=texts.greeting.format(name=name),
            before_button=texts.paragraphs,
            button=texts.button,
            url=demo_url(locale),
            after_button=(texts.after_button.format(per_day=questions_per_day),),
            signature=texts.signature,
            footer=texts.footer,
        )
    )
