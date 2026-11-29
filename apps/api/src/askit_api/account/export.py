"""An account's data as one ZIP (plan, 8.7d; Ley 1581): what the person gave
Askit and what Askit keeps about them, in their language. No vectors, tokens,
costs or internal counters. Pure: the account service gathers the data, each
table through its own package's service, and this lays it out."""

import csv
import io
import json
import zipfile
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from typing import Final
from uuid import UUID

from askit_api.account.export_texts import ExportFile, ExportTexts
from askit_api.assistant.models import AssistantSettings
from askit_api.billing.models import Account, Subscription
from askit_api.businesses.models import Business
from askit_api.conversations.helpers import refusal_kind
from askit_api.conversations.models import Conversation, Message
from askit_api.demo.models import DemoQuestionCount
from askit_api.documents.models import Document
from askit_api.documents.repository import Passage
from askit_api.uncovered.repository import ExportedQuestion
from askit_api.widget.models import WidgetLogo
from askit_api.widget.schemas import WidgetAndLinkOut

# A cell starting with one of these runs as a formula in a spreadsheet.
FORMULA_STARTS: Final = ("=", "+", "-", "@", "\t", "\r")


@dataclass(frozen=True)
class BusinessData:
    business: Business
    assistant: AssistantSettings | None
    channels: WidgetAndLinkOut
    logo: WidgetLogo | None
    documents: Sequence[Document]
    originals: Mapping[UUID, bytes]
    passages: Sequence[Passage]
    messages: Sequence[tuple[Conversation, Message]]
    uncovered: Sequence[ExportedQuestion]


@dataclass(frozen=True)
class AccountData:
    account: Account | None
    subscriptions: Sequence[Subscription]
    demo_counts: Sequence[DemoQuestionCount]
    business: BusinessData | None


def safe_cell(value: object, texts: ExportTexts) -> str:
    """A cell as text, with yes and no in the person's language, and a quote
    before one that a spreadsheet would run as a formula."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return texts.yes if value else texts.no
    if isinstance(value, datetime | date):
        return value.isoformat()
    if isinstance(value, dict | list):
        # Starts with { or [: never a formula.
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, str):
        return "'" + value if value.startswith(FORMULA_STARTS) else value
    return str(value)


def zip_of(files: Mapping[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    return buffer.getvalue()


def export_files(
    data: AccountData, texts: ExportTexts, *, exported_at: datetime, contact_email: str
) -> dict[str, bytes]:
    """The ZIP's files, each named in the person's language."""
    readme = texts.readme.format(date=f"{exported_at:%Y-%m-%d %H:%M}", email=contact_email)
    files = {"README.txt": readme.encode()}
    write = _CsvWriter(texts, files)
    account = data.account
    write(
        "account",
        []
        if account is None
        else [
            [
                account.user_id,
                account.email,
                account.locale,
                account.time_zone,
                account.theme,
                account.card_shadow,
                account.consent_version,
                account.consented_at,
                account.created_at,
            ]
        ],
    )
    write(
        "subscriptions",
        [
            [
                s.id,
                s.status,
                s.current_period_start,
                s.current_period_end,
                s.canceled_at,
                s.ends_at,
                s.ended_at,
            ]
            for s in data.subscriptions
        ],
    )
    write("demo", [[count.day, count.questions] for count in data.demo_counts])
    if data.business is not None:
        _write_business(data.business, write)
        files |= _uploads(data.business, texts)
    return files


class _CsvWriter:
    """Adds one CSV to the files: UTF-8 with its mark, so a spreadsheet reads
    the accents right."""

    def __init__(self, texts: ExportTexts, files: dict[str, bytes]) -> None:
        self._texts = texts
        self._files = files

    def __call__(self, file: ExportFile, rows: Iterable[Sequence[object]]) -> None:
        csv_file = self._texts.files[file]
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(csv_file.columns)
        writer.writerows([safe_cell(value, self._texts) for value in row] for row in rows)
        self._files[csv_file.name] = buffer.getvalue().encode("utf-8-sig")


def _write_business(data: BusinessData, write: _CsvWriter) -> None:
    business, assistant, link, widget = (
        data.business,
        data.assistant,
        data.channels.link,
        data.channels.widget,
    )
    write(
        "business", [[business.id, business.created_at, business.public_slug, business.public_key]]
    )
    write(
        "assistant",
        []
        if assistant is None
        else [
            [
                assistant.name,
                assistant.greeting_es,
                assistant.greeting_en,
                assistant.contact_kind,
                assistant.contact_value,
                assistant.suggested_questions,
            ]
        ],
    )
    write(
        "channels",
        [[link.enabled, widget.enabled, widget.color, widget.position, widget.allowed_origins]],
    )
    write(
        "documents",
        [
            [d.id, d.file_name, d.format, d.source, d.size_bytes, d.status, d.created_at]
            for d in data.documents
        ],
    )
    write(
        "passages",
        [[p.document_id, p.position, p.source_name, p.location, p.content] for p in data.passages],
    )
    write(
        "conversations",
        [
            [
                conversation.id,
                conversation.channel,
                message.position,
                message.created_at,
                message.language,
                message.question,
                message.answer,
                _result(message),
            ]
            for conversation, message in data.messages
        ],
    )
    write(
        "uncovered",
        [
            [q.group_id, q.kind, q.status, q.asked_at, q.channel, q.language, q.question]
            for q in data.uncovered
        ],
    )


def _uploads(data: BusinessData, texts: ExportTexts) -> dict[str, bytes]:
    """The originals and the widget's logo, as the person uploaded them."""
    files = {
        f"{texts.originals_folder}/{document.id}-{document.file_name}": data.originals[document.id]
        for document in data.documents
    }
    if data.logo is not None:
        files[f"logo.{data.logo.content_type.removeprefix('image/')}"] = data.logo.image
    return files


def _result(message: Message) -> str:
    """How the question went, as Conversations sorts it."""
    if message.answerable:
        return "answered"
    return refusal_kind(message.refusal_reason) or "not_documented"
