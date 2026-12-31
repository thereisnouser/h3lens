import pytest

from h3lens.parser.errors import DecodeError
from h3lens.parser.hero_locator import locate_candidate_hero


def signature(hero_id: int = 69, variable: bytes = bytes(12)) -> bytes:
    return (
        bytes.fromhex("ff000000ffffff00ff")
        + bytes([hero_id, 10, 255])
        + b"\xff\xff"
        + variable
        + bytes(4)
    )


@pytest.mark.parametrize("hero_id", [0, 69, 117, 254])
def test_requested_id(hero_id: int) -> None:
    assert locate_candidate_hero(b"header" + signature(hero_id), hero_id) == 6


def test_variable_bytes() -> None:
    assert locate_candidate_hero(signature(variable=bytes(range(12))), 69) == 0


def test_other_id_ignored() -> None:
    assert locate_candidate_hero(signature(77) + signature(), 69) == 30


@pytest.mark.parametrize("data", [b"", signature(77), signature()[:-1]])
def test_missing(data: bytes) -> None:
    with pytest.raises(DecodeError, match="not found"):
        locate_candidate_hero(data, 69)


@pytest.mark.parametrize("hero_id", [-1, 255, 256])
def test_invalid_id(hero_id: int) -> None:
    with pytest.raises(DecodeError, match="Invalid"):
        locate_candidate_hero(signature(), hero_id)


def test_duplicate() -> None:
    with pytest.raises(DecodeError, match="Ambiguous"):
        locate_candidate_hero(signature() * 2, 69)
