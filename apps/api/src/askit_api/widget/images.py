"""A logo's bytes (plan, 8.3c): its format by its first bytes, and a JPEG
without its metadata. Pure functions: nothing is decoded or re-encoded."""

from typing import Final

from askit_api.widget.constants import LogoFormat

_PNG_MAGIC: Final = b"\x89PNG\r\n\x1a\n"
_JPEG_MAGIC: Final = b"\xff\xd8\xff"

# JPEG markers (ITU T.81, B.1.1.3).
_SOI: Final = b"\xff\xd8"
_EOI: Final = 0xD9
_SOS: Final = 0xDA
_COM: Final = 0xFE
_APP0: Final = 0xE0
_APP2: Final = 0xE2
_APP14: Final = 0xEE
_APP_MARKERS: Final = range(0xE0, 0xF0)
# Markers with no length after them: TEM and the restart markers.
_STANDALONE: Final = frozenset({0x01, *range(0xD0, 0xD8)})
_ICC_PROFILE: Final = b"ICC_PROFILE\x00"


def logo_format(data: bytes) -> LogoFormat | None:
    """The format the bytes really are, or None if they're no PNG, JPEG or WebP."""
    if data.startswith(_PNG_MAGIC):
        return "png"
    if data.startswith(_JPEG_MAGIC):
        return "jpeg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return None


def jpeg_without_metadata(data: bytes) -> bytes | None:
    """The JPEG with its metadata dropped and nothing re-encoded: EXIF and XMP
    (APP1), IPTC (APP13), comments, every other application segment, and
    anything after its end. It keeps what decoding needs: JFIF (APP0), the
    color profile (APP2's ICC_PROFILE) and Adobe's color transform (APP14).
    None if its segments don't add up to a picture."""
    if not data.startswith(_SOI):
        return None
    kept = bytearray(_SOI)
    position = len(_SOI)
    has_scan = False
    while position + 1 < len(data):
        if data[position] != 0xFF:
            return None
        marker = data[position + 1]
        if marker == 0xFF:
            # A fill byte before the marker.
            position += 1
            continue
        if marker == _EOI:
            return bytes(kept + data[position : position + 2]) if has_scan else None
        if marker in _STANDALONE:
            kept += data[position : position + 2]
            position += 2
            continue
        end = _segment_end(data, position)
        if end is None:
            return None
        if marker == _SOS:
            has_scan = True
            end = _scan_end(data, end)
            kept += data[position:end]
        elif _is_kept(marker, data[position + 4 : end]):
            kept += data[position:end]
        position = end
    return None


def _segment_end(data: bytes, position: int) -> int | None:
    """Where the segment that starts at `position` ends; its length counts
    itself but not its marker."""
    if position + 4 > len(data):
        return None
    length = int.from_bytes(data[position + 2 : position + 4], "big")
    end = position + 2 + length
    return end if length >= 2 and end <= len(data) else None


def _scan_end(data: bytes, start: int) -> int:
    """Where a scan's coded data ends: at the next marker, which is any 0xFF not
    followed by a stuffed 0x00 or a restart marker."""
    position = start
    while (position := data.find(b"\xff", position)) != -1 and position + 1 < len(data):
        following = data[position + 1]
        if following != 0x00 and following not in _STANDALONE:
            return position
        position += 2
    return len(data)


def _is_kept(marker: int, payload: bytes) -> bool:
    if marker == _COM:
        return False
    if marker not in _APP_MARKERS:
        return True
    return marker in (_APP0, _APP14) or (marker == _APP2 and payload.startswith(_ICC_PROFILE))
