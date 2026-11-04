from typing import Annotated, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field

from askit_api.ingestion.constants import DocumentFormat


class PageLocation(BaseModel):
    kind: Literal["page"] = "page"
    page: int


class SlideLocation(BaseModel):
    kind: Literal["slide"] = "slide"
    slide: int


class RowLocation(BaseModel):
    kind: Literal["row"] = "row"
    # None for CSV, which has a single sheet.
    sheet: str | None = None
    row: int


class SectionLocation(BaseModel):
    kind: Literal["section"] = "section"
    section: str


class DocumentLocation(BaseModel):
    """No finer location: plain text, or what comes before the first heading."""

    kind: Literal["document"] = "document"


# Stored as JSON on each chunk; the citation shows it per format (plan, 5.4).
type BlockLocation = Annotated[
    PageLocation | SlideLocation | RowLocation | SectionLocation | DocumentLocation,
    Field(discriminator="kind"),
]


class ExtractedBlock(BaseModel):
    """A piece of text and where it is. Every extractor returns these, so the
    chunking and the query never depend on a format's library (rules, 2)."""

    model_config = ConfigDict(frozen=True)

    text: str
    location: BlockLocation


class DocumentExtractor(Protocol):
    format_id: DocumentFormat

    def extract(self, data: bytes) -> list[ExtractedBlock]:
        """Raises FileUnreadableError or NoExtractableTextError, never returns []."""
        ...
