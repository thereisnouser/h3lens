from struct import pack_into

import pytest

from h3lens.parser.active_player import PREFIX, SUFFIX
from h3lens.parser.errors import DecodeError
from h3lens.parser.player_array import PREFIX as ARRAY_PREFIX
from h3lens.parser.town_state import (
    CandidateTownStack,
    decode_candidate_player_towns,
    decode_candidate_town_roster,
)


def slot(ids: bytes = b"") -> bytes:
    data = bytearray(149)
    data[12] = 3
    data[22] = len(ids)
    data[24:96] = ids.ljust(72, b"\xff")
    return bytes(data)


def record(town_id: int, owner: int, count: int = 4, mask: int = 1) -> bytes:
    name = b"Town"
    data = bytearray(80 + len(name) + 99)
    data[8:10] = bytes([town_id, owner])
    data[16:18] = b"\xff\xff"
    pack_into("<7I", data, 18, 16, *([0xFFFFFFFF] * 6))
    pack_into("<I", data, 46, count)
    pack_into("<H", data, 78, len(name))
    data[80 : 80 + len(name)] = name
    pack_into("<H", data, 80 + len(name), 14)
    pack_into("<Q", data, 80 + len(name) + 91, mask)
    return bytes(data)


def fixture(ids: bytes = b"\x02\x03") -> bytes:
    return PREFIX + b"\x00" + SUFFIX + b"gap" + ARRAY_PREFIX + slot(ids) + slot() * 7


def test_composition() -> None:
    state = decode_candidate_player_towns(fixture() + record(2, 0) + record(3, 0))
    assert state.player_index == 0
    assert tuple(t.town_id for t in state.towns) == (2, 3)
    assert state.towns[0].name == "Town"
    assert state.towns[0].building_bits == (0,)
    assert state.towns[0].recruitment == (14, 0, 0, 0, 0, 0, 0)
    assert state.towns[0].garrison == (CandidateTownStack(16, 4),) + (None,) * 6


def test_empty() -> None:
    assert decode_candidate_player_towns(fixture(b"")).towns == ()


def test_other_owner_rejected() -> None:
    with pytest.raises(DecodeError):
        decode_candidate_player_towns(fixture(b"\x02") + record(2, 1))


def test_other_town_mutation() -> None:
    data = fixture(b"\x02") + record(2, 0)
    assert decode_candidate_player_towns(data + record(3, 1, 4)) == (
        decode_candidate_player_towns(data + record(3, 1, 99, 1 << 53))
    )


def test_ambiguous() -> None:
    with pytest.raises(DecodeError, match="Ambiguous"):
        decode_candidate_player_towns(fixture(b"\x02") + record(2, 0) * 2)


@pytest.mark.parametrize("data", [b"", slot(b"\x02\x02"), slot(b"\xff")])
def test_invalid_roster(data: bytes) -> None:
    with pytest.raises(DecodeError):
        decode_candidate_town_roster(data)
