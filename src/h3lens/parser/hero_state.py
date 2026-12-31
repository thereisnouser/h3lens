from dataclasses import dataclass

from .hero_decoder import CandidateHeroAttributes, decode_candidate_hero_attributes
from .hero_locator import locate_candidate_hero
from .hero_roster import decode_candidate_hero_roster
from .player_state import select_candidate_player_slot


@dataclass(frozen=True, slots=True)
class CandidateHeroState:
    hero_id: int
    attributes: CandidateHeroAttributes


@dataclass(frozen=True, slots=True)
class CandidatePlayerHeroes:
    player_index: int
    selected_hero: int | None
    heroes: tuple[CandidateHeroState, ...]


def decode_candidate_player_heroes(data: bytes) -> CandidatePlayerHeroes:
    """Compose internal research candidates, not verified visible state."""
    index, slot = select_candidate_player_slot(data)
    roster = decode_candidate_hero_roster(slot)
    heroes = tuple(
        CandidateHeroState(
            hero_id,
            decode_candidate_hero_attributes(
                data, locate_candidate_hero(data, hero_id)
            ),
        )
        for hero_id in roster.hero_ids
    )
    return CandidatePlayerHeroes(index, roster.selected_hero, heroes)
