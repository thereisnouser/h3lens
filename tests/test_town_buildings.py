import pytest

from h3lens.parser.errors import DecodeError
from h3lens.parser.town_buildings import decode_candidate_building_bits


@pytest.mark.parametrize(
    "mask,expected",
    [
        ("8000000000008004", ()),
        ("800000000000a004", (53,)),
        ("800800000000a00c", (11, 53)),
        ("800800000000a04c", (11, 53, 62)),
        ("800800000000a14c", (11, 48, 53, 62)),
        ("810800000000a14c", (0, 11, 48, 53, 62)),
        ("811800000000a15c", (0, 11, 12, 48, 53, 62)),
    ],
)
def test_construction_chain(mask: str, expected: tuple[int, ...]) -> None:
    data = bytes(97) + bytes.fromhex(mask)
    assert decode_candidate_building_bits(data, 6) == expected


@pytest.mark.parametrize("name_end", [-1, 0, 100])
def test_invalid_bounds(name_end: int) -> None:
    with pytest.raises(DecodeError):
        decode_candidate_building_bits(bytes(98), name_end)
