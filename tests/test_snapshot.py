from struct import pack_into

import pytest

from h3lens.parser import snapshot
from h3lens.parser.active_player import PREFIX, SUFFIX
from h3lens.parser.errors import DecodeError
from h3lens.parser.player_array import PREFIX as ARRAY_PREFIX
from h3lens.parser.resources import Resources
from h3lens.parser.snapshot import decode_candidate_snapshot


def record(hero_id: int, experience: int) -> bytes:
    data = bytearray(241)
    data[:10] = bytes.fromhex("ff000000ffffff00ff") + bytes([hero_id])
    data[12:14] = b"\xff\xff"
    pack_into("<III", data, 30, 1500, 1068, experience)
    pack_into("<7I", data, 112, *([0xFFFFFFFF] * 7))
    data[168:181] = f"Hero {hero_id}".encode().ljust(13, b"\x00")
    return bytes(data)


def fixture(index: int, *, other_gold: int = 900, other_xp: int = 80) -> bytes:
    slots = []
    for i in range(8):
        slot = bytearray(149)
        slot[:9] = b"\xff" * 9
        slot[24:96] = b"\xff" * 72
        if i in (0, 5):
            hero_id = 69 if i == 0 else 77
            slot[:2] = bytes([hero_id, hero_id])
            slot[12] = 3
            gold = 100 if i == 0 else other_gold
            pack_into("<7I", slot, 96, 1, 2, 3, 4, 5, 6, gold)
        slots.append(bytes(slot))
    return (
        PREFIX
        + bytes([index])
        + SUFFIX
        + b"gap"
        + ARRAY_PREFIX
        + b"".join(slots)
        + record(69, 20)
        + record(77, other_xp)
    )


@pytest.mark.parametrize("index,hero_id,gold,xp", [(0, 69, 100, 20), (5, 77, 900, 80)])
def test_active_player_snapshot(index: int, hero_id: int, gold: int, xp: int) -> None:
    state = decode_candidate_snapshot(fixture(index))
    assert state.player.player_index == state.heroes.player_index == index
    assert state.player.resources == Resources(1, 2, 3, 4, 5, 6, gold)
    assert state.heroes.selected_hero == hero_id
    assert len(state.heroes.heroes) == 1
    assert state.heroes.heroes[0].hero_id == hero_id
    assert state.heroes.heroes[0].attributes.experience == xp


def test_other_player_mutation() -> None:
    assert decode_candidate_snapshot(fixture(0)) == decode_candidate_snapshot(
        fixture(0, other_gold=1234, other_xp=456)
    )


def test_missing_selected_record() -> None:
    with pytest.raises(DecodeError):
        decode_candidate_snapshot(fixture(5)[:-241])


def test_duplicate_selected_record() -> None:
    with pytest.raises(DecodeError):
        decode_candidate_snapshot(fixture(5) + record(77, 80))


def test_selects_one_candidate_slot(monkeypatch: pytest.MonkeyPatch) -> None:
    select = snapshot.select_candidate_player_slot
    calls = 0

    def counted_select(data: bytes) -> tuple[int, bytes]:
        nonlocal calls
        calls += 1
        return select(data)

    monkeypatch.setattr(snapshot, "select_candidate_player_slot", counted_select)
    result = decode_candidate_snapshot(fixture(5))
    assert result.player.player_index == result.heroes.player_index == 5
    assert calls == 1


def test_decoder_error_propagates() -> None:
    with pytest.raises(DecodeError):
        decode_candidate_snapshot(b"")
