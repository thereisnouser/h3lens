import pytest

from h3lens.parser.binary import BinaryReader
from h3lens.parser.errors import DecodeError


def test_little_endian() -> None:
    reader = BinaryReader(bytes.fromhex("ff 34 12 78 56 34 12"))
    assert reader.u8() == 255
    assert reader.u16() == 0x1234
    assert reader.u32() == 0x12345678
    assert reader.offset == 7
    assert reader.remaining == 0


@pytest.mark.parametrize("size", [-1, 4])
def test_invalid_read_is_atomic(size: int) -> None:
    reader = BinaryReader(b"abc")
    with pytest.raises(DecodeError):
        reader.read(size)
    assert reader.offset == 0


@pytest.mark.parametrize("offset", [-1, 4])
def test_invalid_seek_is_atomic(offset: int) -> None:
    reader = BinaryReader(b"abc")
    reader.seek(1)
    with pytest.raises(DecodeError):
        reader.seek(offset)
    assert reader.offset == 1


def test_seek_and_empty_read() -> None:
    reader = BinaryReader(b"abc")
    reader.seek(3)
    assert reader.read(0) == b""
    with pytest.raises(DecodeError):
        reader.u8()
    reader.seek(0)
    assert reader.read(3) == b"abc"


def test_truncated_integer() -> None:
    reader = BinaryReader(b"abc")
    with pytest.raises(DecodeError):
        reader.u32()
    assert reader.offset == 0
