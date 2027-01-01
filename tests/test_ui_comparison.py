from dataclasses import replace

import pytest

from h3lens.parser.hero_decoder import CandidateArmyStack, CandidateHeroAttributes
from h3lens.parser.hero_state import CandidateHeroState
from h3lens.parser.ui_comparison import ObservedHero, compare_hero


@pytest.fixture
def hero() -> CandidateHeroState:
    return CandidateHeroState(
        69,
        "Example Hero",
        CandidateHeroAttributes(
            1500, 1068, 62, 10, 1, 2, 2, 1,
            (CandidateArmyStack(56, 24), None, None, None, None, None, None),
        ),
    )


@pytest.fixture
def observed() -> ObservedHero:
    return ObservedHero("Example Hero", 62, 10, 1068, 1500, (1, 2, 2, 1), (24, 0, 0, 0, 0, 0, 0))


def test_matching_hero(hero: CandidateHeroState, observed: ObservedHero) -> None:
    assert compare_hero(hero, observed) == (True,) * 7


@pytest.mark.parametrize(
    ("field", "value", "index"),
    [
        ("name", "Other", 0),
        ("experience", 63, 1),
        ("mana", 11, 2),
        ("movement", 1069, 3),
        ("max_movement", 1501, 4),
        ("primary_skills", (2, 2, 2, 1), 5),
        ("army_counts", (25, 0, 0, 0, 0, 0, 0), 6),
    ],
)
def test_hero_mismatch(
    hero: CandidateHeroState, observed: ObservedHero, field: str, value: object, index: int
) -> None:
    flags = compare_hero(hero, replace(observed, **{field: value}))
    assert flags == tuple(i != index for i in range(7))


def test_invalid_army_length(hero: CandidateHeroState, observed: ObservedHero) -> None:
    with pytest.raises(ValueError, match="seven army slots"):
        compare_hero(hero, replace(observed, army_counts=()))
