from struct import unpack_from

from .errors import DecodeError

NAME_OFFSET = 80
MAX_NAME_LENGTH = 64
OBSERVED_PREFIXES = (bytes(8), bytes.fromhex("0110000000000004"))
OBSERVED_MARKERS = (b"\xff\xff", bytes.fromhex("1b1e"))


def locate_candidate_town(data: bytes, town_id: int, player_index: int) -> int:
    """Return candidate name offset; does not authorize export."""
    if not 0 <= town_id < 255 or not 0 <= player_index < 8:
        raise DecodeError("Invalid candidate town reference")
    found = None
    for stem in OBSERVED_PREFIXES:
        prefix = stem + bytes([town_id, player_index])
        cursor = 0
        while (start := data.find(prefix, cursor)) != -1:
            cursor = start + 1
            name = start + NAME_OFFSET
            if name > len(data):
                continue
            if (
                data[start + 10] not in (0, 1)
                or data[start + 16 : start + 18] not in OBSERVED_MARKERS
            ):
                continue
            length = unpack_from("<H", data, name - 2)[0]
            if not 1 <= length <= MAX_NAME_LENGTH or name + length > len(data):
                continue
            if not all(32 <= byte <= 126 for byte in data[name : name + length]):
                continue
            ids = unpack_from("<7I", data, name - 62)
            counts = unpack_from("<7I", data, name - 34)
            if any(
                (i == 0xFFFFFFFF) != (c == 0) for i, c in zip(ids, counts, strict=True)
            ):
                continue
            if found is not None:
                raise DecodeError("Ambiguous candidate town")
            found = name
    if found is None:
        raise DecodeError("Candidate town not found")
    return found
