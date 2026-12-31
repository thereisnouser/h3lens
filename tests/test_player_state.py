import struct

import pytest

from h3lens.parser.active_player import PREFIX, SUFFIX
from h3lens.parser.errors import DecodeError
from h3lens.parser.player_array import PREFIX as ARRAY_PREFIX
from h3lens.parser.player_state import decode_candidate_player_state
from h3lens.parser.resources import Resources


def fixture(index: int, *, inactive: bool = False) -> bytes:
    slots = []
    for i in range(8):
        prefix = b"\xff" * 25 if inactive and i == index else bytes(25)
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
