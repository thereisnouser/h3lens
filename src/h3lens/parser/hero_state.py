from dataclasses import dataclass

from .hero_decoder import CandidateHeroAttributes, decode_candidate_hero_attributes
from .hero_locator import locate_candidate_hero
from .hero_name import decode_candidate_hero_name
from .hero_roster import decode_candidate_hero_roster
from .player_state import select_candidate_player_slot


@dataclass(frozen=True, slots=True)
class CandidateHeroState:
    hero_id: int
    name: str
    attributes: CandidateHeroAttributes


@dataclass(frozen=True, slots=True)
class CandidatePlayerHeroes:
    player_index: int
    selected_hero: int | None
    heroes: tuple[CandidateHeroState, ...]


def decode_hero_slot(data: bytes, index: int, slot: bytes) -> CandidatePlayerHeroes:
    """Resolve hero references from an already selected candidate slot."""
    roster = decode_candidate_hero_roster(slot)
    heroes = []
    for hero_id in roster.hero_ids:
        start = locate_candidate_hero(data, hero_id)
        heroes.append(
            CandidateHeroState(
                hero_id,
                decode_candidate_hero_name(data, start),
                decode_candidate_hero_attributes(data, start),
            )
        )
    return CandidatePlayerHeroes(index, roster.selected_hero, tuple(heroes))


def decode_candidate_player_heroes(data: bytes) -> CandidatePlayerHeroes:
    """Compose internal research candidates, not verified visible state."""
    return decode_hero_slot(data, *select_candidate_player_slot(data))
