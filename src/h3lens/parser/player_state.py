from dataclasses import dataclass

from .active_player import decode_candidate_active_player
from .errors import DecodeError
from .player_array import SLOT_SIZE, locate_candidate_player_array
from .resources import RESOURCE_BLOCK_SIZE, Resources, decode_resources

RESOURCE_OFFSET = 96
INACTIVE_PREFIX = bytes.fromhex("ffffffffffffffffffffff000000000000ff03ff3fff00ffff")
HUMAN_FLAG_OFFSET = 12
HUMAN_FLAG = 3


@dataclass(frozen=True, slots=True)
class CandidatePlayerState:
    player_index: int
    resources: Resources


def select_candidate_player_slot(data: bytes) -> tuple[int, bytes]:
    """Select a research candidate, not an authorization boundary."""
    index = decode_candidate_active_player(data)
    start = locate_candidate_player_array(data) + index * SLOT_SIZE
    slot = data[start : start + SLOT_SIZE]
    if slot[: len(INACTIVE_PREFIX)] == INACTIVE_PREFIX:
        raise DecodeError("Candidate player slot is inactive")
    if slot[HUMAN_FLAG_OFFSET] != HUMAN_FLAG:
        raise DecodeError("Candidate player is not marked human")
    return index, slot


def decode_player_slot(index: int, slot: bytes) -> CandidatePlayerState:
    """Decode resources from an already selected candidate slot."""
    if len(slot) != SLOT_SIZE:
        raise DecodeError("Invalid player slot size")
    offset = RESOURCE_OFFSET
    return CandidatePlayerState(
        player_index=index,
        resources=decode_resources(slot[offset : offset + RESOURCE_BLOCK_SIZE]),
    )


def decode_candidate_player_state(data: bytes) -> CandidatePlayerState:
    """Compose research candidates; never use as an authorization boundary."""
    return decode_player_slot(*select_candidate_player_slot(data))
