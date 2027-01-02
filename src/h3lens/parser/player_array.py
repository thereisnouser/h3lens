from .errors import DecodeError

SLOT_COUNT = 8
SLOT_SIZE = 149
ARRAY_SIZE = SLOT_COUNT * SLOT_SIZE
PREFIX = bytes(11) + b"\x01"
PREFIX_STEM = PREFIX[:-1]
OBSERVED_PREFIX_VALUES = (1, 2)
TOWN_COUNT_OFFSET = 22
TOWN_LIST_OFFSET = 24
TOWN_LIST_END = 96


def _valid_town_region(slot: bytes) -> bool:
    count = slot[TOWN_COUNT_OFFSET]
    if count > TOWN_LIST_END - TOWN_LIST_OFFSET:
        return False
    end = TOWN_LIST_OFFSET + count
    ids = slot[TOWN_LIST_OFFSET:end]
    return (
        0xFF not in ids
        and len(set(ids)) == count
        and slot[end:TOWN_LIST_END] == b"\xff" * (TOWN_LIST_END - end)
    )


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
            slot_start = start + slot * SLOT_SIZE
            if not _valid_town_region(data[slot_start : slot_start + SLOT_SIZE]):
                break
        else:
            if found is not None:
                raise DecodeError("Ambiguous candidate player array")
            found = start
    if found is None:
        raise DecodeError("Candidate player array not found")
    return found
