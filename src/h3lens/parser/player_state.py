from dataclasses import dataclass

from .active_player import decode_candidate_active_player
from .errors import DecodeError
from .player_array import SLOT_SIZE, locate_candidate_player_array
from .resources import RESOURCE_BLOCK_SIZE, Resources, decode_resources

RESOURCE_OFFSET = 96


@dataclass(frozen=True, slots=True)
class CandidatePlayerState:
    player_index: int
    resources: Resources


def decode_candidate_player_state(data: bytes) -> CandidatePlayerState:
    """Compose research candidates; never use as an authorization boundary."""
    index = decode_candidate_active_player(data)
    start = locate_candidate_player_array(data) + index * SLOT_SIZE
    slot = data[start : start + SLOT_SIZE]
    if slot[:25] == b"\xff" * 25:
        raise DecodeError("Candidate player slot is inactive")
    offset = RESOURCE_OFFSET
    return CandidatePlayerState(
        player_index=index,
        resources=decode_resources(slot[offset : offset + RESOURCE_BLOCK_SIZE]),
    )
