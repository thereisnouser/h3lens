import struct

import pytest

from h3lens.parser.errors import DecodeError
from h3lens.parser.resources import Resources, decode_resources


def test_resource_order() -> None:
    block = struct.pack("<7I", 1, 2, 3, 4, 5, 6, 123456)
    assert decode_resources(block) == Resources(1, 2, 3, 4, 5, 6, 123456)


def test_zero_resources() -> None:
    assert decode_resources(bytes(28)) == Resources(0, 0, 0, 0, 0, 0, 0)


def test_unsigned_values() -> None:
    block = struct.pack("<7I", 0, 0, 0, 0, 0, 0, 0xFFFFFFFF)
    assert decode_resources(block).gold == 0xFFFFFFFF


@pytest.mark.parametrize("size", [0, 27, 29, 149])
def test_invalid_block_size(size: int) -> None:
    with pytest.raises(DecodeError):
        decode_resources(bytes(size))
