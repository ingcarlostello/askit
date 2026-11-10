"""Synthetic La Terraza files, built in memory for each test (rules, 16: no
real customer documents). One builder per format."""

import io
from typing import Protocol

from docx import Document as WordDocument
from openpyxl import Workbook
from pptx import Presentation
from pypdf import PdfReader, PdfWriter


def make_pdf(pages: list[list[str]]) -> bytes:
    """A minimal PDF with one text line per entry; an empty page has no text,
    like a scanned one."""
    objects: dict[int, bytes] = {3: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"}
    page_ids = []
    for index, lines in enumerate(pages):
        page_id, content_id = 4 + 2 * index, 5 + 2 * index
        page_ids.append(page_id)
        shown = " T* ".join(f"({_escape(line)}) Tj" for line in lines)
        stream = f"BT /F1 12 Tf 14 TL 72 720 Td {shown} ET".encode() if lines else b""
        objects[content_id] = (
            f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"\nendstream"
        )
        objects[page_id] = (
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792]"
            f" /Resources << /Font << /F1 3 0 R >> >> /Contents {content_id} 0 R >>"
        ).encode()
    kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
    objects[1] = b"<< /Type /Catalog /Pages 2 0 R >>"
    objects[2] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode()

    output = bytearray(b"%PDF-1.4\n")
    offsets: dict[int, int] = {}
    for object_id in sorted(objects):
        offsets[object_id] = len(output)
        output += f"{object_id} 0 obj\n".encode() + objects[object_id] + b"\nendobj\n"
    xref_at = len(output)
    output += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    output += "".join(
        f"{offsets[object_id]:010d} 00000 n \n" for object_id in sorted(objects)
    ).encode()
    output += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_at}\n%%EOF\n"
    ).encode()
    return bytes(output)


def _escape(line: str) -> str:
    return line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def encrypt_pdf(pdf: bytes, password: str = "secret") -> bytes:
    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(pdf)))
    writer.encrypt(password)
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue()


def make_docx() -> bytes:
    document = WordDocument()
    document.add_paragraph("La Terraza, cocina mediterránea.")
    document.add_heading("Horarios", level=1)
    document.add_paragraph("Abrimos de martes a domingo, de 12:00 a 23:00.")
    document.add_heading("Carta", level=1)
    rows = [("Plato", "Precio"), ("Paella", "18 USD"), ("Gazpacho", "")]
    table = document.add_table(rows=len(rows), cols=2)
    for row, values in zip(table.rows, rows, strict=True):
        for cell, value in zip(row.cells, values, strict=True):
            cell.text = value
    return _save(document)


def make_docx_with_a_title() -> bytes:
    """The document's title right above its first heading, with nothing between."""
    document = WordDocument()
    document.add_heading("La Terraza: horarios", level=0)
    document.add_heading("Horarios", level=1)
    document.add_paragraph("Abrimos a las 12.")
    return _save(document)


def make_pptx() -> bytes:
    presentation = Presentation()
    # Layout 1 has a title and a body placeholder.
    slide = presentation.slides.add_slide(presentation.slide_layouts[1])
    slide.shapes.title.text = "Eventos privados"
    slide.placeholders[1].text = "Salón para 40 personas."
    slide.notes_slide.notes_text_frame.text = "Reserva con una semana de anticipación."
    presentation.slides.add_slide(presentation.slide_layouts[6])  # a blank slide
    return _save(presentation)


def make_xlsx() -> bytes:
    workbook = Workbook()
    dishes = workbook.active
    assert dishes is not None
    dishes.title = "Platos"
    dishes.append(["Plato", "Precio", "Alérgenos"])
    dishes.append(["Paella", "18 USD", "Mariscos"])
    dishes.append([None, None, None])
    dishes.append(["Gazpacho", "9 USD", None])
    wines = workbook.create_sheet("Vinos")
    wines.append(["Vino", "Copa"])
    wines.append(["Rioja", "7 USD"])
    return _save(workbook)


class _Savable(Protocol):
    def save(self, stream: io.BytesIO, /) -> object: ...


def _save(document: _Savable) -> bytes:
    output = io.BytesIO()
    document.save(output)
    return output.getvalue()
