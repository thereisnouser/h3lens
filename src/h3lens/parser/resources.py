from dataclasses import dataclass

from .binary import BinaryReader
from .errors import DecodeError

RESOURCE_BLOCK_SIZE = 28


@dataclass(frozen=True, slots=True)
class Resources:
    wood: int
    mercury: int
    ore: int
    sulfur: int
    crystal: int
    gems: int
    gold: int


def decode_resources(block: bytes) -> Resources:
    """Decode a candidate resource block, without inferring player ownership."""
    if len(block) != RESOURCE_BLOCK_SIZE:
        raise DecodeError("Invalid resource block size")
    reader = BinaryReader(block)
    return Resources(
        wood=reader.u32(),
        mercury=reader.u32(),
        ore=reader.u32(),
        sulfur=reader.u32(),
        crystal=reader.u32(),
        gems=reader.u32(),
        gold=reader.u32(),
    )
