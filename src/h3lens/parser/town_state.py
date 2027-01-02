from dataclasses import dataclass
from struct import unpack_from

from .errors import DecodeError
from .player_array import (
    SLOT_SIZE,
    TOWN_COUNT_OFFSET,
    TOWN_LIST_END,
    TOWN_LIST_OFFSET,
)
from .player_state import select_candidate_player_slot
from .town_buildings import decode_candidate_building_bits
from .town_locator import locate_candidate_town
from .town_recruitment import decode_recruitment_at


@dataclass(frozen=True, slots=True)
class CandidateTownStack:
    creature_id: int
    count: int


@dataclass(frozen=True, slots=True)
class CandidateTown:
    town_id: int
    name: str
    garrison: tuple[CandidateTownStack | None, ...]
    recruitment: tuple[int, ...]
    building_bits: tuple[int, ...]


@dataclass(frozen=True, slots=True)
class CandidatePlayerTowns:
    player_index: int
    towns: tuple[CandidateTown, ...]


def decode_candidate_town_roster(slot: bytes) -> tuple[int, ...]:
    if len(slot) != SLOT_SIZE:
        raise DecodeError("Invalid player slot size")
    count = slot[TOWN_COUNT_OFFSET]
    end = TOWN_LIST_OFFSET + count
    if end > TOWN_LIST_END:
        raise DecodeError("Invalid candidate town count")
    ids = tuple(slot[TOWN_LIST_OFFSET:end])
    if 255 in ids or len(set(ids)) != count:
        raise DecodeError("Invalid candidate town identifiers")
    if slot[end:TOWN_LIST_END] != b"\xff" * (TOWN_LIST_END - end):
        raise DecodeError("Invalid candidate town padding")
    return ids


def decode_town_slot(data: bytes, index: int, slot: bytes) -> CandidatePlayerTowns:
    """Resolve town references from an already selected candidate slot."""
    towns = []
    for town_id in decode_candidate_town_roster(slot):
        name = locate_candidate_town(data, town_id, index)
        length = unpack_from("<H", data, name - 2)[0]
        ids = unpack_from("<7I", data, name - 62)
        counts = unpack_from("<7I", data, name - 34)
        garrison = tuple(
            None if i == 0xFFFFFFFF else CandidateTownStack(i, c)
            for i, c in zip(ids, counts, strict=True)
        )
        towns.append(
            CandidateTown(
                town_id,
                data[name : name + length].decode("ascii"),
                garrison,
                decode_recruitment_at(data, name + length),
                decode_candidate_building_bits(data, name + length),
            )
        )
    return CandidatePlayerTowns(index, tuple(towns))


def decode_candidate_player_towns(data: bytes) -> CandidatePlayerTowns:
    """Research composition only; does not authorize export."""
    return decode_town_slot(data, *select_candidate_player_slot(data))
