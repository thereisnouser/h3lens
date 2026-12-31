from dataclasses import dataclass

from .errors import DecodeError
from .hero_state import CandidatePlayerHeroes, decode_candidate_player_heroes
from .player_state import CandidatePlayerState, decode_candidate_player_state


@dataclass(frozen=True, slots=True)
class CandidateSnapshot:
    player: CandidatePlayerState
    heroes: CandidatePlayerHeroes


def decode_candidate_snapshot(data: bytes) -> CandidateSnapshot:
    """Compose internal candidates without granting export authorization."""
    player = decode_candidate_player_state(data)
    heroes = decode_candidate_player_heroes(data)
    if player.player_index != heroes.player_index:
        raise DecodeError("Candidate player indices disagree")
    return CandidateSnapshot(player, heroes)
