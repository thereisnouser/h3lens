from .errors import DecodeError

SLOT_COUNT = 8
SLOT_SIZE = 149
ARRAY_SIZE = SLOT_COUNT * SLOT_SIZE
PREFIX = bytes(11) + b"\x01"
PREFIX_STEM = PREFIX[:-1]
OBSERVED_PREFIX_VALUES = (1, 2)
MARKER = b"\xff" * 71
MARKER_OFFSET = 25
OBSERVED_MARKER_HEADS = (0xFF, 0x03)


def locate_candidate_player_array(data: bytes) -> int:
    """Locate a structural candidate only; does not establish ownership."""
    found: int | None = None
    cursor = 0
    while (prefix := data.find(PREFIX_STEM, cursor)) != -1:
        cursor = prefix + 1
        start = prefix + len(PREFIX)
        if start + ARRAY_SIZE > len(data):
            continue
        if data[start - 1] not in OBSERVED_PREFIX_VALUES:
            continue
        for slot in range(SLOT_COUNT):
            marker_start = start + slot * SLOT_SIZE + MARKER_OFFSET
            if (
                data[marker_start] not in OBSERVED_MARKER_HEADS
                or data[marker_start + 1 : marker_start + len(MARKER)] != MARKER[1:]
            ):
                break
        else:
            if found is not None:
                raise DecodeError("Ambiguous candidate player array")
            found = start
    if found is None:
        raise DecodeError("Candidate player array not found")
    return found
