import struct

import pytest

from h3lens.parser.active_player import PREFIX, SUFFIX
from h3lens.parser.errors import DecodeError
from h3lens.parser.player_array import PREFIX as ARRAY_PREFIX
from h3lens.parser.player_state import decode_candidate_player_state
from h3lens.parser.resources import Resources


def fixture(index: int, *, inactive: bool = False, human: bool = True) -> bytes:
    slots = []
    for i in range(8):
        prefix = bytearray(25)
        prefix[12] = 3 if human else 0
        if inactive and i == index:
            prefix = bytes.fromhex("ffffffffffffffffffffff000000000000ff03ff3fff00ffff")
        resources = struct.pack("<7I", i, 2, 3, 4, 5, 6, 1000 + i)
        slots.append(prefix + b"\xff" * 71 + resources + bytes(25))
    return PREFIX + bytes([index]) + SUFFIX + b"gap" + ARRAY_PREFIX + b"".join(slots)


@pytest.mark.parametrize("index", range(8))
def test_selects_candidate_slot(index: int) -> None:
    state = decode_candidate_player_state(fixture(index))
    assert state.player_index == index
    assert state.resources == Resources(index, 2, 3, 4, 5, 6, 1000 + index)


def test_inactive_candidate_rejected() -> None:
    with pytest.raises(DecodeError, match="inactive"):
        decode_candidate_player_state(fixture(5, inactive=True))


@pytest.mark.parametrize("data", [b"", fixture(0)[:-1], fixture(0) * 2])
def test_invalid_candidates_rejected(data: bytes) -> None:
    with pytest.raises(DecodeError):
        decode_candidate_player_state(data)


def test_nonhuman_candidate_rejected() -> None:
    with pytest.raises(DecodeError, match="not marked human"):
        decode_candidate_player_state(fixture(5, human=False))


@pytest.mark.parametrize("index", range(8))
def test_other_slots_resources_do_not_change_candidate(index: int) -> None:
    original = fixture(index)
    changed = bytearray(original)
    array_start = 17 + 3 + 12
    for other in range(8):
        if other != index:
            offset = array_start + other * 149 + 96
            struct.pack_into("<7I", changed, offset, 99, 88, 77, 66, 55, 44, 999999)
    assert decode_candidate_player_state(bytes(changed)) == (
        decode_candidate_player_state(original)
    )
