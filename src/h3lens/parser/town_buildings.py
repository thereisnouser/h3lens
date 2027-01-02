from struct import unpack_from

from .errors import DecodeError

BUILDING_MASK_OFFSET = 91
BUILDING_MASK_SIZE = 8
# Observed in the controlled Rampart construction chain.
_OBSERVED_BITS = (0, 11, 12, 48, 53, 62)


def decode_candidate_building_bits(data: bytes, name_end: int) -> tuple[int, ...]:
    """Return observed set bits, not a complete or faction-independent catalog."""
    start = name_end + BUILDING_MASK_OFFSET
    if name_end < 0 or start + BUILDING_MASK_SIZE > len(data):
        raise DecodeError("Truncated candidate building mask")
    mask = unpack_from("<Q", data, start)[0]
    return tuple(bit for bit in _OBSERVED_BITS if mask & (1 << bit))
