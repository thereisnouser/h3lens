import zlib
from pathlib import Path
from struct import pack

import pytest

from h3lens.parser.container import inspect_save
from h3lens.parser.errors import IntegrityError, SizeLimitError, UnsupportedFormatError
from h3lens.parser.research_container import OBSERVED_HEADER, read_research_container

HEADER = b"H3SVG\x00\x00\x00\x2c\x00\x00\x00\x0b"


def member(payload: bytes = HEADER, *, bad_crc: bool = False) -> bytes:
    encoder = zlib.compressobj(wbits=-zlib.MAX_WBITS)
    compressed = encoder.compress(payload) + encoder.flush()
    return (
        OBSERVED_HEADER
        + compressed
        + pack("<II", zlib.crc32(payload) ^ int(bad_crc), len(payload))
    )


@pytest.mark.parametrize("bad_crc", [False, True])
def test_read(tmp_path: Path, bad_crc: bool) -> None:
    path = tmp_path / "save"
    original = member(bad_crc=bad_crc)
    path.write_bytes(original)
    result = read_research_container(path)
    assert result.data == HEADER
    assert result.crc_matches is not bad_crc
    assert "H3SVG" not in repr(result)
    assert path.read_bytes() == original
    if bad_crc:
        with pytest.raises(IntegrityError):
            inspect_save(path)


@pytest.mark.parametrize("kind", ["size", "truncated", "trailing", "multiple", "bad"])
def test_integrity(tmp_path: Path, kind: str) -> None:
    data = member()
    variants = {
        "size": data[:-1] + b"\x01",
        "truncated": data[:-1],
        "trailing": data + b"x",
        "multiple": data + data,
        "bad": OBSERVED_HEADER + b"\x07" + data[-8:],
    }
    path = tmp_path / "save"
    path.write_bytes(variants[kind])
    with pytest.raises(IntegrityError):
        read_research_container(path)


@pytest.mark.parametrize("data", [b"unknown", member(b"unknown")])
def test_unsupported(tmp_path: Path, data: bytes) -> None:
    path = tmp_path / "save"
    path.write_bytes(data)
    with pytest.raises(UnsupportedFormatError):
        read_research_container(path)


@pytest.mark.parametrize("limit", [1, 100])
def test_limits(tmp_path: Path, limit: int) -> None:
    path = tmp_path / "save"
    path.write_bytes(member(HEADER + b"x" * 1000))
    with pytest.raises(SizeLimitError):
        read_research_container(path, limit=limit)
