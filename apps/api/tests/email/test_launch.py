"""The launch email in both languages (rules, 12 and 18)."""

from html import escape

import pytest

from askit_api.core.i18n import Locale
from askit_api.email.launch import LAUNCH_EMAIL, render_launch_email


@pytest.mark.parametrize(
    ("locale", "greeting", "link"),
    [
        ("es", "Hola, Ana:", "https://askit.site/es/demo"),
        ("en", "Hi Ana,", "https://askit.site/en/demo"),
    ],
)
def test_greets_by_name_and_links_the_demo_in_each_language(
    locale: Locale, greeting: str, link: str
) -> None:
    texts = LAUNCH_EMAIL[locale]

    email = render_launch_email(locale, name="Ana", questions_per_day=10)

    assert email.subject == texts.subject
    questions = texts.after_button.format(per_day=10)
    for expected in (greeting, link, questions, texts.footer):
        assert expected in email.text
        assert escape(expected) in email.html
    assert f'<html lang="{locale}">' in email.html


def test_escapes_the_name_in_the_html_and_keeps_it_in_the_text() -> None:
    email = render_launch_email("es", name="<b>Ana</b>", questions_per_day=10)

    assert "<b>" not in email.html
    assert "Hola, &lt;b&gt;Ana&lt;/b&gt;:" in email.html
    assert "Hola, <b>Ana</b>:" in email.text


@pytest.mark.parametrize("locale", ["es", "en"])
def test_has_no_images_and_links_only_the_demo(locale: Locale) -> None:
    email = render_launch_email(locale, name="Ana", questions_per_day=10)

    assert "<img" not in email.html
    assert email.html.count("href=") == 1
