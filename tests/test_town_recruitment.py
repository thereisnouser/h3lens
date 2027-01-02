from struct import pack_into

import pytest

from h3lens.parser.errors import DecodeError
from h3lens.parser.town_recruitment import decode_candidate_recruitment


def record(first: tuple[int, ...], second: tuple[int, ...]) -> bytes:
    name = b"Forest"
    data = bytearray(80 + len(name) + 28)
    data[8:10] = bytes([2, 0])
    data[16:18] = b"\xff\xff"
    pack_into("<7I", data, 18, *([0xFFFFFFFF] * 7))
    pack_into("<H", data, 78, len(name))
    data[80 : 80 + len(name)] = name
    pack_into("<14H", data, 80 + len(name), *first, *second)
    return bytes(data)


EMPTY = (0,) * 7
STOCK = (14, 8, 7, 5, 3, 2, 1)


@pytest.mark.parametrize("first,second", [(STOCK, EMPTY), (EMPTY, STOCK)])
def test_single_group(first: tuple[int, ...], second: tuple[int, ...]) -> None:
    assert decode_candidate_recruitment(record(first, second), 2, 0) == STOCK


def test_empty_groups() -> None:
    assert decode_candidate_recruitment(record(EMPTY, EMPTY), 2, 0) == EMPTY


def test_overlapping_tiers_rejected() -> None:
    with pytest.raises(DecodeError, match="Ambiguous"):
        decode_candidate_recruitment(record(STOCK, STOCK), 2, 0)


def test_truncated_group() -> None:
    with pytest.raises(DecodeError, match="Truncated"):
        decode_candidate_recruitment(record(STOCK, EMPTY)[:-1], 2, 0)


def test_wrong_owner() -> None:
    with pytest.raises(DecodeError):
        decode_candidate_recruitment(record(STOCK, EMPTY), 2, 1)


@pytest.mark.parametrize("stock", [14, 13])
def test_mixed_dwelling_stock(stock: int) -> None:
    first = (0, 8, 0, 0, 0, 0, 0)
    second = (stock, 0, 0, 0, 0, 0, 0)
    assert decode_candidate_recruitment(record(first, second), 2, 0) == (
        stock,
        8,
        0,
        0,
        0,
        0,
        0,
    )
