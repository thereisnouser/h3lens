from struct import unpack_from

from .errors import DecodeError
from .town_locator import locate_candidate_town

POOL_SIZE = 28


def decode_candidate_recruitment(
    data: bytes, town_id: int, player_index: int
) -> tuple[int, ...]:
    """Return candidate tier availability; not verified for public export."""
    name = locate_candidate_town(data, town_id, player_index)
    length = unpack_from("<H", data, name - 2)[0]
    return decode_recruitment_at(data, name + length)


def decode_recruitment_at(data: bytes, start: int) -> tuple[int, ...]:
    """Decode a candidate block at an already located name end."""
    if start < 0 or start + POOL_SIZE > len(data):
        raise DecodeError("Truncated candidate recruitment block")
    values = unpack_from("<14H", data, start)
    first, second = values[:7], values[7:]
    if any(a and b for a, b in zip(first, second, strict=True)):
        raise DecodeError("Ambiguous candidate recruitment groups")
    return tuple(a or b for a, b in zip(first, second, strict=True))
