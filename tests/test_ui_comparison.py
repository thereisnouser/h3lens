from dataclasses import replace

import pytest

from h3lens.parser.hero_decoder import CandidateArmyStack, CandidateHeroAttributes
from h3lens.parser.hero_state import CandidateHeroState, CandidatePlayerHeroes
from h3lens.parser.player_state import CandidatePlayerState
from h3lens.parser.resources import Resources
from h3lens.parser.snapshot import CandidateSnapshot
from h3lens.parser.town_state import CandidatePlayerTowns
from h3lens.parser.ui_comparison import (
    ObservedHero,
    compare_army_types,
    compare_hero,
    compare_resources,
    compare_roster,
)


@pytest.fixture
def hero() -> CandidateHeroState:
    return CandidateHeroState(
        69,
        "Example Hero",
        CandidateHeroAttributes(
            1500,
            1068,
            62,
            10,
            1,
            2,
            2,
            1,
            (CandidateArmyStack(56, 24), None, None, None, None, None, None),
        ),
    )


@pytest.fixture
def observed() -> ObservedHero:
    return ObservedHero(
        "Example Hero", 62, 10, 1068, 1500, (1, 2, 2, 1), (24, 0, 0, 0, 0, 0, 0)
    )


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
    hero: CandidateHeroState,
    observed: ObservedHero,
    field: str,
    value: object,
    index: int,
) -> None:
    flags = compare_hero(hero, replace(observed, **{field: value}))
    assert flags == tuple(i != index for i in range(7))


def test_invalid_army_length(hero: CandidateHeroState, observed: ObservedHero) -> None:
    with pytest.raises(ValueError, match="seven army slots"):
        compare_hero(hero, replace(observed, army_counts=()))


@pytest.fixture
def snapshot(hero: CandidateHeroState) -> CandidateSnapshot:
    return CandidateSnapshot(
        CandidatePlayerState(0, Resources(20, 10, 20, 10, 10, 10, 17500)),
        CandidatePlayerHeroes(0, hero.hero_id, (hero,)),
        CandidatePlayerTowns(0, ()),
    )


def test_resources(snapshot: CandidateSnapshot) -> None:
    assert compare_resources(snapshot, (20, 10, 20, 10, 10, 10, 17500)) == (True,) * 7
    assert compare_resources(snapshot, (20, 10, 20, 10, 10, 10, 0)) == (
        True,
        True,
        True,
        True,
        True,
        True,
        False,
    )


def test_invalid_resource_length(snapshot: CandidateSnapshot) -> None:
    with pytest.raises(ValueError, match="seven resource values"):
        compare_resources(snapshot, ())


@pytest.mark.parametrize(
    ("index", "names", "selected", "flags"),
    [
        (0, ("Example Hero",), "Example Hero", (True, True, True)),
        (5, ("Example Hero",), "Example Hero", (False, True, True)),
        (0, (), "Example Hero", (True, False, True)),
        (0, ("Example Hero",), None, (True, True, False)),
    ],
)
def test_roster(
    snapshot: CandidateSnapshot,
    index: int,
    names: tuple[str, ...],
    selected: str | None,
    flags: tuple[bool, bool, bool],
) -> None:
    assert (
        compare_roster(
            snapshot, player_index=index, hero_names=names, selected_name=selected
        )
        == flags
    )


def test_army_types(hero: CandidateHeroState) -> None:
    assert (
        compare_army_types(hero, ("Skeleton", None, None, None, None, None, None))
        == (True,) * 7
    )


def test_unknown_army_type(hero: CandidateHeroState) -> None:
    attributes = replace(
        hero.attributes,
        army=(CandidateArmyStack(999, 24), *hero.attributes.army[1:]),
    )
    changed = replace(hero, attributes=attributes)
    assert compare_army_types(changed, (None,) * 7) == (False, *([True] * 6))


def test_wrong_army_type(hero: CandidateHeroState) -> None:
    assert compare_army_types(hero, ("Wight", None, None, None, None, None, None)) == (
        False,
        *([True] * 6),
    )


def test_ambiguous_selection(snapshot: CandidateSnapshot) -> None:
    hero = snapshot.heroes.heroes[0]
    changed = replace(
        snapshot,
        heroes=replace(snapshot.heroes, heroes=(hero, replace(hero, hero_id=77))),
    )
    assert compare_roster(
        changed,
        player_index=0,
        hero_names=(hero.name, hero.name),
        selected_name=hero.name,
    ) == (True, True, False)


@pytest.mark.parametrize(
    ("value", "flag"),
    [(None, None), (0, False), (1068, True), (1069, False)],
)
def test_partial_movement(
    hero: CandidateHeroState,
    observed: ObservedHero,
    value: int | None,
    flag: bool | None,
) -> None:
    assert compare_hero(hero, replace(observed, movement=value)) == (
        True,
        True,
        True,
        flag,
        True,
        True,
        True,
    )
