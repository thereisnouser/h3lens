import zlib
from pathlib import Path

from .errors import IntegrityError, SizeLimitError, UnsupportedFormatError

DEFAULT_LIMIT = 64 * 1024 * 1024


def validate_size_limit(limit: int) -> None:
    if not 0 < limit <= DEFAULT_LIMIT:
        raise ValueError("Invalid size limit")


def read_compressed_input(path: Path, limit: int) -> bytes:
    validate_size_limit(limit)
    with path.open("rb") as stream:
        compressed = stream.read(limit + 1)
    if len(compressed) > limit:
        raise SizeLimitError("Compressed input exceeds limit")
    return compressed


def validate_scenario_header(data: bytes) -> None:
    if len(data) < 13 or data[:5] != b"H3SVG" or (data[8], data[12]) != (44, 11):
        raise UnsupportedFormatError("Unknown scenario header")


def inspect_save(path: Path, *, limit: int = DEFAULT_LIMIT) -> None:
    """Validate one gzip member and the observed scenario header without exporting data."""
    compressed = read_compressed_input(path, limit)
    if not compressed.startswith(b"\x1f\x8b\x08"):
        raise UnsupportedFormatError("Unknown container")
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    try:
        data = decoder.decompress(compressed, limit + 1)
    except zlib.error:
        raise IntegrityError("Invalid gzip member") from None
    if len(data) > limit or decoder.unconsumed_tail:
        raise SizeLimitError("Decoded input exceeds limit")
    if not decoder.eof or decoder.unused_data:
        raise IntegrityError("Incomplete member or trailing data")
    validate_scenario_header(data)
