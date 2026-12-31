from dataclasses import dataclass

from .errors import DecodeError
from .player_array import SLOT_SIZE

EMPTY_HERO = 0xFF


@dataclass(frozen=True, slots=True)
class CandidateHeroRoster:
    selected_hero: int | None
    hero_ids: tuple[int, ...]


def decode_candidate_hero_roster(slot: bytes) -> CandidateHeroRoster:
    """Decode empirical roster references from one candidate player slot."""
    if len(slot) != SLOT_SIZE:
        raise DecodeError("Invalid player slot size")
    selected = None if slot[0] == EMPTY_HERO else slot[0]
    heroes = tuple(value for value in slot[1:9] if value != EMPTY_HERO)
    if len(set(heroes)) != len(heroes):
        raise DecodeError("Duplicate candidate hero identifiers")
    if selected is not None and selected not in heroes:
        raise DecodeError("Selected hero missing from candidate roster")
    return CandidateHeroRoster(selected, heroes)
