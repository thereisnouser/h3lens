import pytest

from h3lens.parser.errors import DecodeError
from h3lens.parser.hero_name import decode_candidate_hero_name


@pytest.mark.parametrize("name", [b"Isra", b"Xsi", b"Custom Name!"])
def test_name(name: bytes) -> None:
    data = bytes(170) + name.ljust(13, b"\x00") + b"\x01"
    assert decode_candidate_hero_name(data, 2) == name.decode("ascii")


@pytest.mark.parametrize(
    "window",
    [
        bytes(13),
        b"A" * 13,
        b"A\x00B".ljust(13, b"\x00"),
        b"\xff".ljust(13, b"\x00"),
        b"A\x1f".ljust(13, b"\x00"),
    ],
)
def test_unsupported(window: bytes) -> None:
    with pytest.raises(DecodeError, match="Unsupported"):
        decode_candidate_hero_name(bytes(168) + window, 0)


@pytest.mark.parametrize("start", [-1, 1])
def test_bounds(start: int) -> None:
    with pytest.raises(DecodeError, match="bounds"):
        decode_candidate_hero_name(bytes(181), start)
