from .errors import DecodeError

PREFIX = bytes.fromhex("ff000000ffffff00ff")
SIGNATURE_SIZE = 30


def locate_candidate_hero(data: bytes, hero_id: int) -> int:
    """Locate one empirical signature, without establishing ownership."""
    if not 0 <= hero_id < 255:
        raise DecodeError("Invalid candidate hero identifier")
    needle = PREFIX + bytes([hero_id])
    found: int | None = None
    cursor = 0
    while (start := data.find(needle, cursor)) != -1:
        cursor = start + 1
        if start + SIGNATURE_SIZE > len(data):
            continue
        if data[start + 12 : start + 14] != b"\xff\xff":
            continue
        if data[start + 26 : start + 30] != bytes(4):
            continue
        if found is not None:
            raise DecodeError("Ambiguous candidate hero signature")
        found = start
    if found is None:
        raise DecodeError("Candidate hero signature not found")
    return found
