"""Synthetic logos for the tests: only the bytes that tell a format apart, and
JPEGs built segment by segment. None of them is a picture."""

from typing import Final

PNG: Final = b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + bytes(17)
WEBP: Final = b"RIFF" + (20).to_bytes(4, "little") + b"WEBPVP8 " + bytes(12)
GIF: Final = b"GIF89a" + bytes(16)
SVG: Final = b'<svg xmlns="http://www.w3.org/2000/svg"/>'

SOI: Final = b"\xff\xd8"
EOI: Final = b"\xff\xd9"


def segment(marker: int, payload: bytes) -> bytes:
    """A JPEG segment: its marker, its length (which counts itself) and its payload."""
    return bytes((0xFF, marker)) + (len(payload) + 2).to_bytes(2, "big") + payload


JFIF: Final = segment(0xE0, b"JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00")
EXIF: Final = segment(0xE1, b"Exif\x00\x00GPS 4.6097,-74.0817")
XMP: Final = segment(0xE1, b"http://ns.adobe.com/xap/1.0/\x00<x:xmpmeta>Carlos</x:xmpmeta>")
ICC: Final = segment(0xE2, b"ICC_PROFILE\x00\x01\x01sRGB")
MPF: Final = segment(0xE2, b"MPF\x00second picture")
IPTC: Final = segment(0xED, b"Photoshop 3.0\x008BIM caption")
ADOBE: Final = segment(0xEE, b"Adobe\x00\x64\x00\x00\x00\x00\x01")
COMMENT: Final = segment(0xFE, b"made on a phone")
TABLES: Final = segment(0xDB, bytes(65)) + segment(0xC0, bytes(15)) + segment(0xC4, bytes(30))
SCAN: Final = segment(0xDA, bytes(10)) + b"\x12\xff\x00\x34\xff\xd0\x56"

# What a JPEG keeps of itself without its metadata.
JPEG_IMAGE: Final = SOI + JFIF + ICC + ADOBE + TABLES + SCAN + EOI
# The same picture, with everything a phone or an editor adds.
JPEG_WITH_METADATA: Final = (
    SOI + JFIF + EXIF + XMP + ICC + MPF + IPTC + ADOBE + COMMENT + TABLES + SCAN + EOI
) + b"trailing thumbnail"
