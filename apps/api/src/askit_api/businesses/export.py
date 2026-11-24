"""An owner's data as one ZIP (plan, 8.4d2; Ley 1581), for
scripts/export_business.py to send on a request until Account's export (8.7d)
moves this builder into its service. Each table is read through its own
package. No vectors, no usage metrics: what the person gave Askit, and what
Askit keeps about them."""

import csv
import io
import json
import zipfile
from collections.abc import Iterable, Sequence
from datetime import date, datetime
from typing import Final

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant import repository as assistant_repository
from askit_api.billing import repository as billing_repository
from askit_api.businesses import repository
from askit_api.businesses.models import Business
from askit_api.channels import repository as channels_repository
from askit_api.conversations import repository as conversations_repository
from askit_api.demo import repository as demo_repository
from askit_api.documents import repository as documents_repository
from askit_api.documents.helpers import storage_key
from askit_api.storage.base import FileStorage
from askit_api.widget import repository as widget_repository

# A cell starting with one of these runs as a formula in a spreadsheet.
FORMULA_STARTS: Final = ("=", "+", "-", "@", "\t", "\r")

README: Final = """Askit: tus datos / your data

ES: Los datos de tu cuenta y de tu negocio en Askit, como los guardamos. Los
archivos .csv se abren con cualquier hoja de cálculo; una celda que empieza
con ' es texto, no una fórmula.
EN: Your account's and your business's data in Askit, as we keep it. The .csv
files open in any spreadsheet; a cell starting with ' is text, not a formula.

account.csv            tu cuenta / your account
subscriptions.csv      tu plan Pro / your Pro plan
demo_questions.csv     preguntas a la demo por día / demo questions per day
business.csv           tu negocio / your business
assistant.csv          tu asistente / your assistant
channels.csv           tu link y tu widget / your link and widget
logo.*                 el logo de tu widget / your widget's logo
documents.csv          tus documentos / your documents
originals/             tus archivos originales / your original files
passages.csv           los fragmentos de tus documentos / your documents' passages
conversations.csv      las conversaciones de tus clientes / your customers' chats
"""


def safe_cell(value: object) -> str:
    """A cell as text, with a quote before one that a spreadsheet would run
    as a formula."""
    if value is None:
        return ""
    if isinstance(value, datetime | date):
        return value.isoformat()
    if isinstance(value, dict | list):
        # Starts with { or [: never a formula.
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, str):
        return "'" + value if value.startswith(FORMULA_STARTS) else value
    return str(value)


def csv_bytes(header: Sequence[str], rows: Iterable[Sequence[object]]) -> bytes:
    """UTF-8 with its mark, so a spreadsheet reads the accents right."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(header)
    writer.writerows([safe_cell(value) for value in row] for row in rows)
    return buffer.getvalue().encode("utf-8-sig")


def zip_of(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    return buffer.getvalue()


async def export_owner_data(
    session: AsyncSession, storage: FileStorage, owner_user_id: str
) -> bytes:
    """The ZIP of everything Askit keeps of the account and its business,
    originals included. As the owner role until 8.7."""
    files = {"README.txt": README.encode()}
    files |= await _account_files(session, owner_user_id)
    business = await repository.find_by_owner(session, owner_user_id)
    if business is not None:
        files |= await _business_files(session, storage, business)
    return zip_of(files)


async def _account_files(session: AsyncSession, user_id: str) -> dict[str, bytes]:
    account = await billing_repository.find_account(session, user_id)
    subscriptions = await billing_repository.list_subscriptions(session, user_id)
    demo_counts = await demo_repository.list_counts(session, user_id)
    return {
        "account.csv": csv_bytes(
            ["user_id", "email", "language", "consent_version", "consented_at", "created_at"],
            []
            if account is None
            else [
                [
                    account.user_id,
                    account.email,
                    account.locale,
                    account.consent_version,
                    account.consented_at,
                    account.created_at,
                ]
            ],
        ),
        "subscriptions.csv": csv_bytes(
            ["id", "status", "period_start", "period_end", "canceled_at", "ends_at", "ended_at"],
            [
                [
                    item.id,
                    item.status,
                    item.current_period_start,
                    item.current_period_end,
                    item.canceled_at,
                    item.ends_at,
                    item.ended_at,
                ]
                for item in subscriptions
            ],
        ),
        "demo_questions.csv": csv_bytes(
            ["day", "questions"], [[count.day, count.questions] for count in demo_counts]
        ),
    }


async def _business_files(
    session: AsyncSession, storage: FileStorage, business: Business
) -> dict[str, bytes]:
    files = {
        "business.csv": csv_bytes(
            ["id", "created_at", "link_address", "widget_key"],
            [[business.id, business.created_at, business.public_slug, business.public_key]],
        )
    }
    assistant = await assistant_repository.find_settings(session, business.id)
    files["assistant.csv"] = csv_bytes(
        ["name", "greeting_en", "greeting_es", "contact_kind", "contact", "suggested_questions"],
        []
        if assistant is None
        else [
            [
                assistant.name,
                assistant.greeting_en,
                assistant.greeting_es,
                assistant.contact_kind,
                assistant.contact_value,
                assistant.suggested_questions,
            ]
        ],
    )
    channels = await channels_repository.find_settings(session, business.id)
    files["channels.csv"] = csv_bytes(
        ["link_on", "widget_on", "widget_color", "widget_position", "widget_sites"],
        []
        if channels is None
        else [
            [
                channels.link_enabled,
                channels.widget_enabled,
                channels.widget_color,
                channels.widget_position,
                channels.allowed_origins,
            ]
        ],
    )
    logo = await widget_repository.find_logo(session, business.id)
    if logo is not None:
        files[f"logo.{logo.content_type.removeprefix('image/')}"] = logo.image
    documents = await documents_repository.list_documents(session, business.id)
    files["documents.csv"] = csv_bytes(
        ["id", "file_name", "format", "size_bytes", "status", "created_at"],
        [[d.id, d.file_name, d.format, d.size_bytes, d.status, d.created_at] for d in documents],
    )
    for document in documents:
        original = await storage.get(storage_key(business.id, document.id))
        files[f"originals/{document.id}-{document.file_name}"] = original
    passages = await documents_repository.list_passages(session, business.id)
    files["passages.csv"] = csv_bytes(
        ["document_id", "position", "source", "location", "text"],
        [[p.document_id, p.position, p.source_name, p.location, p.content] for p in passages],
    )
    messages = await conversations_repository.list_all_messages(session, business.id)
    files["conversations.csv"] = csv_bytes(
        ["conversation_id", "channel", "position", "asked_at", "question", "answer", "answered"],
        [
            [
                conversation.id,
                conversation.channel,
                message.position,
                message.created_at,
                message.question,
                message.answer,
                message.answerable,
            ]
            for conversation, message in messages
        ],
    )
    return files
