import pytest

from h3lens.parser.errors import DecodeError
from h3lens.parser.hero_roster import (
    CandidateHeroRoster,
    decode_candidate_hero_roster,
)


def fixture(selected: int, heroes: tuple[int, ...]) -> bytes:
    return bytes([selected, *heroes]) + b"\xff" * (8 - len(heroes)) + bytes(140)


@pytest.mark.parametrize(
    ("selected", "heroes", "expected"),
    [
        (255, (), CandidateHeroRoster(None, ())),
        (255, (69,), CandidateHeroRoster(None, (69,))),
        (77, (69, 77), CandidateHeroRoster(77, (69, 77))),
        (69, (69, 77), CandidateHeroRoster(69, (69, 77))),
        (0, (0,), CandidateHeroRoster(0, (0,))),
        (7, tuple(range(8)), CandidateHeroRoster(7, tuple(range(8)))),
        (77, (69, 255, 77), CandidateHeroRoster(77, (69, 77))),
    ],
)
def test_candidate_roster(
    selected: int, heroes: tuple[int, ...], expected: CandidateHeroRoster
) -> None:
    assert decode_candidate_hero_roster(fixture(selected, heroes)) == expected


@pytest.mark.parametrize("size", [0, 8, 148, 150])
def test_invalid_slot_size(size: int) -> None:
    with pytest.raises(DecodeError, match="size"):
        decode_candidate_hero_roster(bytes(size))


def test_duplicate_heroes() -> None:
    with pytest.raises(DecodeError, match="Duplicate"):
        decode_candidate_hero_roster(fixture(69, (69, 69)))


@pytest.mark.parametrize("heroes", [(), (77,)])
def test_selected_hero_missing(heroes: tuple[int, ...]) -> None:
    with pytest.raises(DecodeError, match="missing"):
        decode_candidate_hero_roster(fixture(69, heroes))
