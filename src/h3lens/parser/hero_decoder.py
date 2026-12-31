from dataclasses import dataclass
from struct import unpack_from

from .errors import DecodeError

NAME_OFFSET = 168
MIN_RECORD_SIZE = NAME_OFFSET + 73
EMPTY_CREATURE = 0xFFFFFFFF


@dataclass(frozen=True, slots=True)
class CandidateArmyStack:
    creature_id: int
    count: int


@dataclass(frozen=True, slots=True)
class CandidateHeroAttributes:
    max_movement: int
    movement: int
    experience: int
    mana: int
    attack: int
    defense: int
    spell_power: int
    knowledge: int
    army: tuple[CandidateArmyStack | None, ...]


def decode_candidate_hero_attributes(
    data: bytes, start: int
) -> CandidateHeroAttributes:
    """Decode numeric fields at a candidate signature offset."""
    if start < 0 or start + MIN_RECORD_SIZE > len(data):
        raise DecodeError("Candidate hero attributes out of bounds")
    name = start + NAME_OFFSET
    maximum, movement, experience = unpack_from("<III", data, name - 138)
    (mana,) = unpack_from("<H", data, name - 122)
    attack, defense, power, knowledge = unpack_from("<4B", data, name + 69)
    ids = unpack_from("<7I", data, name - 56)
    counts = unpack_from("<7I", data, name - 28)
    army: list[CandidateArmyStack | None] = []
    for creature_id, count in zip(ids, counts, strict=True):
        if creature_id == EMPTY_CREATURE:
            if count != 0:
                raise DecodeError("Empty candidate army slot has nonzero count")
            army.append(None)
        else:
            if count == 0:
                raise DecodeError("Occupied candidate army slot has zero count")
            army.append(CandidateArmyStack(creature_id, count))
    return CandidateHeroAttributes(
        maximum,
        movement,
        experience,
        mana,
        attack,
        defense,
        power,
        knowledge,
        tuple(army),
    )
