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
    assert result.towns.player_index == 5
    assert result.towns.towns == ()
    assert calls == 1


def test_decoder_error_propagates() -> None:
    with pytest.raises(DecodeError):
        decode_candidate_snapshot(b"")


def town_record(
    town_id: int, owner: int, count: int, stock: int = 14, mask: int = 1
) -> bytes:
    data = bytearray(183)
    data[8:10] = bytes([town_id, owner])
    data[16:18] = b"\xff\xff"
    pack_into("<7I", data, 18, 16, *([0xFFFFFFFF] * 6))
    pack_into("<I", data, 46, count)
    pack_into("<H", data, 78, 4)
    data[80:84] = b"Town"
    pack_into("<H", data, 84, stock)
    pack_into("<Q", data, 175, mask)
    return bytes(data)


def town_fixture(index: int, other_count: int = 9, other_stock: int = 14) -> bytes:
    data = bytearray(fixture(index))
    start = len(PREFIX) + 1 + len(SUFFIX) + 3 + len(ARRAY_PREFIX)
    for owner, town_id in ((0, 2), (5, 3)):
        slot = start + owner * 149
        data[slot + 22] = 1
        data[slot + 24] = town_id
    return (
        bytes(data) + town_record(2, 0, 4) + town_record(3, 5, other_count, other_stock)
    )


@pytest.mark.parametrize("index,town_id,count", [(0, 2, 4), (5, 3, 9)])
def test_snapshot_towns(index: int, town_id: int, count: int) -> None:
    result = decode_candidate_snapshot(town_fixture(index))
    assert result.towns.player_index == index
    assert len(result.towns.towns) == 1
    town = result.towns.towns[0]
    assert town.town_id == town_id
    assert town.name == "Town"
    assert town.building_bits == (0,)
    assert town.garrison[0].count == count
    assert town.recruitment == (14, 0, 0, 0, 0, 0, 0)


def test_other_town_isolation() -> None:
    assert decode_candidate_snapshot(town_fixture(0)) == decode_candidate_snapshot(
        town_fixture(0, other_count=99, other_stock=99)
    )


def test_missing_town_rejected() -> None:
    with pytest.raises(DecodeError):
        decode_candidate_snapshot(town_fixture(5)[:-183])


def test_ambiguous_recruitment_rejected() -> None:
    data = bytearray(town_fixture(5))
    pack_into("<H", data, len(data) - 85, 1)
    with pytest.raises(DecodeError, match="Ambiguous candidate recruitment"):
        decode_candidate_snapshot(bytes(data))


def test_truncated_recruitment_rejected() -> None:
    with pytest.raises(DecodeError, match="Truncated candidate recruitment"):
        decode_candidate_snapshot(town_fixture(5)[:-72])


def test_mixed_recruitment_snapshot() -> None:
    data = bytearray(town_fixture(5))
    values = (0, 8, 0, 0, 0, 0, 0, 13, 0, 0, 0, 0, 0, 0)
    pack_into("<14H", data, len(data) - 99, *values)
    result = decode_candidate_snapshot(bytes(data))
    assert result.towns.towns[0].recruitment == (13, 8, 0, 0, 0, 0, 0)


def test_truncated_buildings_rejected() -> None:
    with pytest.raises(DecodeError, match="Truncated candidate building mask"):
        decode_candidate_snapshot(town_fixture(5)[:-1])


def test_other_building_isolation() -> None:
    data = bytearray(town_fixture(0))
    pack_into("<Q", data, len(data) - 8, 1 << 53)
    assert decode_candidate_snapshot(bytes(data)) == decode_candidate_snapshot(
        town_fixture(0)
    )
