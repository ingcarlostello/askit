"""What the export says to the person, in each language (plan, 8.7d): the
README, the files' names and their columns, approved by Carlos on 2026-11-29
with design 2j. The values stay as Askit keeps them; the README explains the
codes."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final, Literal

from askit_api.core.i18n import Locale

# The export's CSV files, each named and headed in the person's language.
type ExportFile = Literal[
    "account",
    "subscriptions",
    "demo",
    "business",
    "assistant",
    "channels",
    "documents",
    "passages",
    "conversations",
    "uncovered",
]


@dataclass(frozen=True)
class CsvFile:
    name: str
    columns: tuple[str, ...]


@dataclass(frozen=True)
class ExportTexts:
    # With {date}, when the copy was made (UTC), and {email}, Askit's address.
    readme: str
    # With {date}: the day the copy was made (UTC).
    archive_name: str
    originals_folder: str
    yes: str
    no: str
    files: Mapping[ExportFile, CsvFile]


README_ES: Final = """Askit · Tus datos

Una copia de todo lo que Askit guarda de tu cuenta y de tu negocio, tal como
estaba el {date} (UTC). La descargaste desde Cuenta → Tus datos.

Los archivos .csv se abren con cualquier hoja de cálculo. Las fechas y horas
están en UTC. Si una celda empieza con un apóstrofo ('), es texto: lo pusimos
para que ninguna celda se ejecute como fórmula al abrir el archivo.

cuenta.csv            Tu cuenta: correo, idioma, zona horaria, apariencia y
                      cuándo aceptaste los términos.
suscripciones.csv     Tu plan Pro: cada suscripción, su estado y sus fechas.
demo.csv              Cuántas preguntas hiciste a la demo cada día.
negocio.csv           Tu negocio: la dirección de tu enlace y la clave de tu widget.
asistente.csv         Tu asistente: nombre, saludos, canal de contacto y
                      preguntas sugeridas.
canales.csv           Tu enlace y tu widget: si están encendidos, el color, la
                      posición y los sitios permitidos.
logo.*                El logo de tu widget, si subiste uno.
documentos.csv        Tus documentos: nombre, formato, tamaño y estado.
originales/           Tus archivos, tal como los subiste.
fragmentos.csv        Los fragmentos de tus documentos con los que responde tu
                      asistente, con su ubicación.
conversaciones.csv    Las preguntas a tu asistente y sus respuestas, de tus
                      clientes y de tus pruebas.
sin_responder.csv     Las preguntas que tu asistente no pudo responder, en los
                      grupos que ves en el panel.

Algunos valores son códigos:
- Canal: link (tu enlace), widget (tu widget), test (Probar mi bot), demo (la demo).
- Resultado y tipo: answered (respondida con fuente), not_documented (no está
  en tus documentos), off_topic (fuera de tema).
- Estado de un documento: ready (listo), processing (procesándose),
  pending (en espera), error (no se pudo leer).
- Origen de un documento: upload (archivo subido), paste (texto pegado).
- Estado de un grupo sin responder: open (abierto), resolved (resuelto),
  dismissed (descartado).

No incluye los vectores con los que buscamos en tus documentos, ni costos ni
métricas internas.

¿Algo falta o no se entiende? Escríbenos a {email}.
"""

README_EN: Final = """Askit · Your data

A copy of everything Askit keeps of your account and your business, as it was
on {date} (UTC). You downloaded it from Account → Your data.

The .csv files open in any spreadsheet. Dates and times are in UTC. A cell
that starts with an apostrophe (') is text: we added it so no cell runs as a
formula when you open the file.

account.csv           Your account: email, language, time zone, appearance and
                      when you accepted the terms.
subscriptions.csv     Your Pro plan: each subscription, its status and its dates.
demo.csv              How many questions you asked the demo each day.
business.csv          Your business: your link's address and your widget's key.
assistant.csv         Your assistant: name, greetings, contact channel and
                      suggested questions.
channels.csv          Your link and your widget: whether they're on, the color,
                      the position and the allowed sites.
logo.*                Your widget's logo, if you uploaded one.
documents.csv         Your documents: name, format, size and status.
originals/            Your files, as you uploaded them.
passages.csv          The passages of your documents your assistant answers
                      from, with where each one is.
conversations.csv     The questions to your assistant and its answers, from your
                      customers and your tests.
uncovered.csv         The questions your assistant couldn't answer, in the
                      groups you see in the dashboard.

Some values are codes:
- Channel: link (your link), widget (your widget), test (Test my bot), demo (the demo).
- Result and kind: answered (answered with a source), not_documented (not in
  your documents), off_topic (off topic).
- A document's status: ready, processing, pending (waiting), error (couldn't be read).
- A document's source: upload (uploaded file), paste (pasted text).
- An uncovered group's status: open, resolved, dismissed.

It doesn't include the vectors we search your documents with, nor costs or
internal metrics.

Something missing or unclear? Write to us at {email}.
"""

EXPORT_TEXTS: Final[Mapping[Locale, ExportTexts]] = {
    "es": ExportTexts(
        readme=README_ES,
        archive_name="askit-datos-{date}.zip",
        originals_folder="originales",
        yes="sí",
        no="no",
        files={
            "account": CsvFile(
                "cuenta.csv",
                (
                    "Id de usuario",
                    "Correo",
                    "Idioma",
                    "Zona horaria",
                    "Tema",
                    "Sombra de las tarjetas",
                    "Versión de los términos",
                    "Términos aceptados el",
                    "Cuenta creada el",
                ),
            ),
            "subscriptions": CsvFile(
                "suscripciones.csv",
                (
                    "Id de la suscripción",
                    "Estado",
                    "Inicio del periodo",
                    "Fin del periodo",
                    "Cancelada el",
                    "Termina el",
                    "Terminó el",
                ),
            ),
            "demo": CsvFile("demo.csv", ("Día", "Preguntas")),
            "business": CsvFile(
                "negocio.csv",
                ("Id del negocio", "Creado el", "Dirección del enlace", "Clave del widget"),
            ),
            "assistant": CsvFile(
                "asistente.csv",
                (
                    "Nombre",
                    "Saludo en español",
                    "Saludo en inglés",
                    "Tipo de contacto",
                    "Contacto",
                    "Preguntas sugeridas",
                ),
            ),
            "channels": CsvFile(
                "canales.csv",
                (
                    "Enlace encendido",
                    "Widget encendido",
                    "Color del widget",
                    "Posición del widget",
                    "Sitios del widget",
                ),
            ),
            "documents": CsvFile(
                "documentos.csv",
                (
                    "Id del documento",
                    "Nombre",
                    "Formato",
                    "Origen",
                    "Tamaño (bytes)",
                    "Estado",
                    "Subido el",
                ),
            ),
            "passages": CsvFile(
                "fragmentos.csv",
                ("Id del documento", "Posición", "Nombre del documento", "Ubicación", "Texto"),
            ),
            "conversations": CsvFile(
                "conversaciones.csv",
                (
                    "Id de la conversación",
                    "Canal",
                    "Posición",
                    "Preguntada el",
                    "Idioma",
                    "Pregunta",
                    "Respuesta",
                    "Resultado",
                ),
            ),
            "uncovered": CsvFile(
                "sin_responder.csv",
                ("Id del grupo", "Tipo", "Estado", "Preguntada el", "Canal", "Idioma", "Pregunta"),
            ),
        },
    ),
    "en": ExportTexts(
        readme=README_EN,
        archive_name="askit-data-{date}.zip",
        originals_folder="originals",
        yes="yes",
        no="no",
        files={
            "account": CsvFile(
                "account.csv",
                (
                    "User id",
                    "Email",
                    "Language",
                    "Time zone",
                    "Theme",
                    "Card shadow",
                    "Terms version",
                    "Terms accepted on",
                    "Account created on",
                ),
            ),
            "subscriptions": CsvFile(
                "subscriptions.csv",
                (
                    "Subscription id",
                    "Status",
                    "Period start",
                    "Period end",
                    "Canceled on",
                    "Ends on",
                    "Ended on",
                ),
            ),
            "demo": CsvFile("demo.csv", ("Day", "Questions")),
            "business": CsvFile(
                "business.csv", ("Business id", "Created on", "Link address", "Widget key")
            ),
            "assistant": CsvFile(
                "assistant.csv",
                (
                    "Name",
                    "Spanish greeting",
                    "English greeting",
                    "Contact type",
                    "Contact",
                    "Suggested questions",
                ),
            ),
            "channels": CsvFile(
                "channels.csv",
                ("Link on", "Widget on", "Widget color", "Widget position", "Widget sites"),
            ),
            "documents": CsvFile(
                "documents.csv",
                (
                    "Document id",
                    "Name",
                    "Format",
                    "Source",
                    "Size (bytes)",
                    "Status",
                    "Uploaded on",
                ),
            ),
            "passages": CsvFile(
                "passages.csv", ("Document id", "Position", "Document name", "Location", "Text")
            ),
            "conversations": CsvFile(
                "conversations.csv",
                (
                    "Conversation id",
                    "Channel",
                    "Position",
                    "Asked on",
                    "Language",
                    "Question",
                    "Answer",
                    "Result",
                ),
            ),
            "uncovered": CsvFile(
                "uncovered.csv",
                ("Group id", "Kind", "Status", "Asked on", "Channel", "Language", "Question"),
            ),
        },
    ),
}
