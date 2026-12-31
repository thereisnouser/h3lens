from struct import pack_into

import pytest

from h3lens.parser.errors import DecodeError
from h3lens.parser.hero_decoder import (
    CandidateArmyStack,
    CandidateHeroAttributes,
    decode_candidate_hero_attributes,
)


def sample() -> bytearray:
    data = bytearray(241)
    pack_into("<III", data, 30, 1500, 1068, 62)
    pack_into("<H", data, 46, 10)
    pack_into("<7I", data, 112, 56, 0xFFFFFFFF, 56, 60, *([0xFFFFFFFF] * 3))
    pack_into("<7I", data, 140, 24, 0, 7, 6, 0, 0, 0)
    pack_into("<4B", data, 237, 1, 2, 2, 1)
    return data


def test_attributes_and_slot_order() -> None:
    assert decode_candidate_hero_attributes(b"prefix" + bytes(sample()), 6) == (
        CandidateHeroAttributes(
            1500,
            1068,
            62,
            10,
            1,
            2,
            2,
            1,
            (
                CandidateArmyStack(56, 24),
                None,
                CandidateArmyStack(56, 7),
                CandidateArmyStack(60, 6),
                None,
                None,
                None,
            ),
        )
    )


@pytest.mark.parametrize("start", [-1, 1, 241])
def test_bounds(start: int) -> None:
    with pytest.raises(DecodeError, match="bounds"):
        decode_candidate_hero_attributes(bytes(sample()), start)


def test_truncated() -> None:
    with pytest.raises(DecodeError, match="bounds"):
        decode_candidate_hero_attributes(bytes(sample()[:-1]), 0)


@pytest.mark.parametrize(("offset", "value"), [(144, 1), (140, 0)])
def test_inconsistent_army(offset: int, value: int) -> None:
    data = sample()
    pack_into("<I", data, offset, value)
    with pytest.raises(DecodeError, match="slot"):
        decode_candidate_hero_attributes(bytes(data), 0)


def test_empty_army() -> None:
    data = sample()
    pack_into("<7I", data, 112, *([0xFFFFFFFF] * 7))
    pack_into("<7I", data, 140, *([0] * 7))
    assert decode_candidate_hero_attributes(bytes(data), 0).army == (None,) * 7
