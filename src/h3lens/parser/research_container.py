import zlib
from dataclasses import dataclass, field
from pathlib import Path
from struct import unpack

from .container import (
    DEFAULT_LIMIT,
    read_compressed_input,
    validate_scenario_header,
    validate_size_limit,
)
from .errors import IntegrityError, SizeLimitError, UnsupportedFormatError

OBSERVED_HEADER = bytes.fromhex("1f8b080000000000000b")


@dataclass(frozen=True, slots=True)
class ResearchContainer:
    data: bytes = field(repr=False)
    crc_matches: bool


def read_research_container(
    path: Path, *, limit: int = DEFAULT_LIMIT
) -> ResearchContainer:
    """Read an observed container for internal research, not verified export."""
    return decode_research_container(read_compressed_input(path, limit), limit=limit)


def decode_research_container(
    compressed: bytes, *, limit: int = DEFAULT_LIMIT
) -> ResearchContainer:
    """Decode a single immutable research input."""
    validate_size_limit(limit)
    if len(compressed) > limit:
        raise SizeLimitError("Compressed input exceeds limit")
    if not compressed.startswith(OBSERVED_HEADER):
        raise UnsupportedFormatError("Unknown research container header")
    decoder = zlib.decompressobj(-zlib.MAX_WBITS)
    try:
        data = decoder.decompress(compressed[len(OBSERVED_HEADER) :], limit + 1)
    except zlib.error:
        raise IntegrityError("Invalid DEFLATE stream") from None
    if len(data) > limit or decoder.unconsumed_tail:
        raise SizeLimitError("Decoded input exceeds limit")
    if not decoder.eof or len(decoder.unused_data) != 8:
        raise IntegrityError("Incomplete stream or unexpected trailer")
    crc, size = unpack("<II", decoder.unused_data)
    if size != len(data):
        raise IntegrityError("Invalid ISIZE")
    validate_scenario_header(data)
    return ResearchContainer(data, crc == zlib.crc32(data))
