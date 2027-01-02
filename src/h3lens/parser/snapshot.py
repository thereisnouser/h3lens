from dataclasses import dataclass

from .hero_state import CandidatePlayerHeroes, decode_hero_slot
from .player_state import (
    CandidatePlayerState,
    decode_player_slot,
    select_candidate_player_slot,
)
from .town_state import CandidatePlayerTowns, decode_town_slot


@dataclass(frozen=True, slots=True)
class CandidateSnapshot:
    player: CandidatePlayerState
    heroes: CandidatePlayerHeroes
    towns: CandidatePlayerTowns


def decode_candidate_snapshot(data: bytes) -> CandidateSnapshot:
    """Compose internal candidates without granting export authorization."""
    index, slot = select_candidate_player_slot(data)
    return CandidateSnapshot(
        decode_player_slot(index, slot),
        decode_hero_slot(data, index, slot),
        decode_town_slot(data, index, slot),
    )
