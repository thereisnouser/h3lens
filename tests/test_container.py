import gzip
from pathlib import Path

import pytest

from h3lens.parser.container import inspect_save
from h3lens.parser.errors import IntegrityError, SizeLimitError, UnsupportedFormatError

HEADER = b"H3SVG\x00\x00\x00\x2c\x00\x00\x00\x0b"


def test_valid_header(tmp_path: Path) -> None:
    path = tmp_path / "synthetic"
    original = gzip.compress(HEADER)
    path.write_bytes(original)
    assert inspect_save(path) is None
    assert path.read_bytes() == original


@pytest.mark.parametrize(
    "payload", [b"", b"unknown", HEADER[:12], HEADER[:-1] + b"\x00"]
)
def test_unknown_header(tmp_path: Path, payload: bytes) -> None:
    path = tmp_path / "synthetic"
    path.write_bytes(gzip.compress(payload))
    with pytest.raises(UnsupportedFormatError):
        inspect_save(path)


@pytest.mark.parametrize("kind", ["crc", "size", "truncated", "trailing", "multiple"])
def test_integrity(tmp_path: Path, kind: str) -> None:
    path = tmp_path / "synthetic"
    data = gzip.compress(HEADER)
    variants = {
        "crc": data[:-8] + bytes([data[-8] ^ 1]) + data[-7:],
        "size": data[:-1] + bytes([data[-1] ^ 1]),
        "truncated": data[:-1],
        "trailing": data + b"x",
        "multiple": data + data,
    }
    path.write_bytes(variants[kind])
    with pytest.raises(IntegrityError):
        inspect_save(path)


def test_limits(tmp_path: Path) -> None:
    path = tmp_path / "synthetic"
    path.write_bytes(gzip.compress(HEADER + b"x" * 1000))
    with pytest.raises(SizeLimitError):
        inspect_save(path, limit=100)
    with pytest.raises(SizeLimitError):
        inspect_save(path, limit=1)


def test_unknown_container(tmp_path: Path) -> None:
    path = tmp_path / "synthetic"
    path.write_bytes(HEADER)
    with pytest.raises(UnsupportedFormatError):
        inspect_save(path)
