import pytest

from h3lens.parser.active_player import decode_candidate_active_player
from h3lens.parser.errors import DecodeError


def fixture(index: int) -> bytes:
    return bytes(8) + bytes([index]) + b"\x00\x00\x00\x01\x00\x00\x00\xff"


@pytest.mark.parametrize("index", range(8))
def test_candidate_at_variable_offset(index: int) -> None:
    assert decode_candidate_active_player(b"header" * index + fixture(index)) == index


@pytest.mark.parametrize("index", [8, 255])
def test_invalid_index(index: int) -> None:
    with pytest.raises(DecodeError, match="Invalid"):
        decode_candidate_active_player(fixture(index))


@pytest.mark.parametrize("data", [b"", fixture(0)[1:], fixture(0)[:-1]])
def test_missing_candidate(data: bytes) -> None:
    with pytest.raises(DecodeError, match="not found"):
        decode_candidate_active_player(data)


@pytest.mark.parametrize("second", [0, 5, 255])
def test_ambiguous_candidates(second: int) -> None:
    with pytest.raises(DecodeError, match="Ambiguous"):
        decode_candidate_active_player(fixture(0) + fixture(second))
