import pytest

from askit_api.widget.images import jpeg_without_metadata, logo_format
from tests.widget.images import (
    EOI,
    GIF,
    JFIF,
    JPEG_IMAGE,
    JPEG_WITH_METADATA,
    PNG,
    SCAN,
    SOI,
    SVG,
    TABLES,
    WEBP,
    segment,
)


@pytest.mark.parametrize(
    ("data", "expected"),
    [(PNG, "png"), (JPEG_IMAGE, "jpeg"), (WEBP, "webp"), (GIF, None), (SVG, None), (b"", None)],
)
def test_tells_a_logo_by_its_first_bytes(data: bytes, expected: str | None) -> None:
    assert logo_format(data) == expected


def test_a_riff_file_that_isnt_webp_is_no_logo() -> None:
    assert logo_format(b"RIFF" + bytes(4) + b"WAVEfmt ") is None


def test_drops_a_jpegs_metadata_and_keeps_its_picture() -> None:
    assert jpeg_without_metadata(JPEG_WITH_METADATA) == JPEG_IMAGE


def test_a_jpeg_without_metadata_comes_back_unchanged() -> None:
    assert jpeg_without_metadata(JPEG_IMAGE) == JPEG_IMAGE


def test_keeps_every_scan_of_a_progressive_jpeg() -> None:
    progressive = SOI + JFIF + TABLES + SCAN + segment(0xC4, bytes(20)) + SCAN + EOI

    assert jpeg_without_metadata(progressive) == progressive


def test_fill_bytes_before_a_marker_are_allowed() -> None:
    jpeg = SOI + b"\xff" + JFIF + TABLES + SCAN + EOI

    assert jpeg_without_metadata(jpeg) == SOI + JFIF + TABLES + SCAN + EOI


@pytest.mark.parametrize(
    "broken",
    [
        PNG,
        SOI + JFIF[:6],
        SOI + b"\xff\xe1\x00\x01",
        SOI + JFIF + b"\x00garbage" + EOI,
        SOI + JFIF + TABLES + SCAN,
        SOI + JFIF + TABLES + EOI,
    ],
    ids=[
        "not a jpeg",
        "cut segment",
        "impossible length",
        "bytes between segments",
        "no end",
        "no picture",
    ],
)
def test_a_jpeg_whose_segments_dont_add_up_is_unreadable(broken: bytes) -> None:
    assert jpeg_without_metadata(broken) is None
