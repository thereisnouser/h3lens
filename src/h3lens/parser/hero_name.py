from .errors import DecodeError
from .hero_decoder import NAME_OFFSET

NAME_WINDOW_SIZE = 13


def decode_candidate_hero_name(data: bytes, start: int) -> str:
    """Decode the observed ASCII name window, not a proven string format."""
    offset = start + NAME_OFFSET
    if start < 0 or offset + NAME_WINDOW_SIZE > len(data):
        raise DecodeError("Candidate hero name out of bounds")
    window = data[offset : offset + NAME_WINDOW_SIZE]
    name, separator, padding = window.partition(b"\x00")
    if not name or not separator or any(padding):
        raise DecodeError("Unsupported candidate hero name padding")
    if any(not 32 <= value <= 126 for value in name):
        raise DecodeError("Unsupported candidate hero name encoding")
    return name.decode("ascii")
