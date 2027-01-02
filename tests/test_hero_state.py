from struct import pack_into

import pytest

from h3lens.parser.active_player import PREFIX, SUFFIX
from h3lens.parser.errors import DecodeError
from h3lens.parser.hero_state import decode_candidate_player_heroes
from h3lens.parser.player_array import PREFIX as ARRAY_PREFIX


def record(hero_id: int, experience: int = 62) -> bytes:
    data = bytearray(241)
    data[:10] = bytes.fromhex("ff000000ffffff00ff") + bytes([hero_id])
    data[12:14] = b"\xff\xff"
    pack_into("<III", data, 30, 1500, 1068, experience)
    pack_into("<7I", data, 112, *([0xFFFFFFFF] * 7))
    name = f"Hero {hero_id}".encode("ascii")
    data[168:181] = name.ljust(13, b"\x00")
    return bytes(data)


def fixture(index: int = 0, *, human: bool = True, empty: bool = False) -> bytes:
    slots = []
    for i in range(8):
        slot = bytearray(149)
        slot[:9] = b"\xff" * 9
        if i == index and not empty:
            slot[:3] = bytes([77, 69, 77])
        elif i != index:
            slot[1] = 88
        slot[12] = 3 if human else 0
        slot[24:96] = b"\xff" * 72
        slots.append(bytes(slot))
    return PREFIX + bytes([index]) + SUFFIX + b"gap" + ARRAY_PREFIX + b"".join(slots)


@pytest.mark.parametrize("index", range(8))
def test_composition(index: int) -> None:
    state = decode_candidate_player_heroes(
        fixture(index) + record(77, 1074) + record(69)
    )
    assert state.player_index == index
    assert state.selected_hero == 77
    assert tuple(hero.hero_id for hero in state.heroes) == (69, 77)
    assert tuple(hero.name for hero in state.heroes) == ("Hero 69", "Hero 77")
    assert tuple(hero.attributes.experience for hero in state.heroes) == (62, 1074)


def test_empty_roster() -> None:
    state = decode_candidate_player_heroes(fixture(empty=True))
    assert state.heroes == ()
    assert state.selected_hero is None


def test_other_hero_attributes_do_not_change_candidate() -> None:
    data = fixture() + record(69) + record(77)
    assert decode_candidate_player_heroes(data + record(88, 1)) == (
        decode_candidate_player_heroes(data + record(88, 999))
    )


def test_nonhuman_rejected() -> None:
    with pytest.raises(DecodeError, match="not marked human"):
        decode_candidate_player_heroes(fixture(human=False))


@pytest.mark.parametrize("records", [record(69), record(69) * 2 + record(77)])
def test_missing_or_ambiguous_record(records: bytes) -> None:
    with pytest.raises(DecodeError):
        decode_candidate_player_heroes(fixture() + records)


def test_unsupported_own_name_rejected() -> None:
    invalid = bytearray(record(69))
    invalid[168] = 255
    with pytest.raises(DecodeError, match="name encoding"):
        decode_candidate_player_heroes(fixture() + bytes(invalid) + record(77))


def test_unsupported_other_name_ignored() -> None:
    data = fixture() + record(69) + record(77)
    invalid = bytearray(record(88))
    invalid[168] = 255
    assert decode_candidate_player_heroes(data + bytes(invalid)) == (
        decode_candidate_player_heroes(data)
    )
