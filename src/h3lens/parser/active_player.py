from .errors import DecodeError

PREFIX = bytes(8)
SUFFIX = b"\x00\x00\x00\x01\x00\x00\x00\xff"


def decode_candidate_active_player(data: bytes) -> int:
    """Return an empirical turn-index candidate, not an ownership guarantee."""
    found: int | None = None
    cursor = 0
    while (offset := data.find(SUFFIX, cursor)) != -1:
        cursor = offset + 1
        index = offset - 1
        if index < len(PREFIX) or data[index - len(PREFIX) : index] != PREFIX:
            continue
        if found is not None:
            raise DecodeError("Ambiguous active player candidate")
        found = data[index]
    if found is None:
        raise DecodeError("Active player candidate not found")
    if not 0 <= found < 8:
        raise DecodeError("Invalid active player index")
    return found
