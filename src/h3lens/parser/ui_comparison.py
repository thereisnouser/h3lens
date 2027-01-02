"""Compare internal candidates against manually observed UI values."""

from dataclasses import dataclass

from h3lens.catalog.creatures import candidate_creature_name
from h3lens.parser.hero_state import CandidateHeroState
from h3lens.parser.snapshot import CandidateSnapshot
from h3lens.parser.town_state import CandidateTown


def compare_resources(
    snapshot: CandidateSnapshot, expected: tuple[int, ...]
) -> tuple[bool, ...]:
    """Return only equality flags in the UI resource order."""
    if len(expected) != 7:
        raise ValueError("Expected seven resource values")
    resources = snapshot.player.resources
    actual = (
        resources.wood,
        resources.mercury,
        resources.ore,
        resources.sulfur,
        resources.crystal,
        resources.gems,
        resources.gold,
    )
    return tuple(a == b for a, b in zip(actual, expected, strict=True))


@dataclass(frozen=True, slots=True)
class ObservedHero:
    name: str
    experience: int | None
    mana: int | None
    movement: int | None
    max_movement: int | None
    primary_skills: tuple[int, int, int, int]
    army_counts: tuple[int, ...]


def compare_hero(
    hero: CandidateHeroState, expected: ObservedHero
) -> tuple[bool | None, ...]:
    """Compare observed fields without returning candidate values."""
    if len(expected.army_counts) != 7:
        raise ValueError("Expected seven army slots")
    attributes = hero.attributes
    skills = (
        attributes.attack,
        attributes.defense,
        attributes.spell_power,
        attributes.knowledge,
    )
    counts = tuple(0 if stack is None else stack.count for stack in attributes.army)
    return (
        hero.name == expected.name,
        None
        if expected.experience is None
        else attributes.experience == expected.experience,
        None if expected.mana is None else attributes.mana == expected.mana,
        None if expected.movement is None else attributes.movement == expected.movement,
        None
        if expected.max_movement is None
        else attributes.max_movement == expected.max_movement,
        skills == expected.primary_skills,
        counts == expected.army_counts,
    )


def compare_roster(
    snapshot: CandidateSnapshot,
    *,
    player_index: int,
    hero_names: tuple[str, ...],
    selected_name: str | None,
) -> tuple[bool, bool, bool]:
    """Compare UI player, roster and selection without exposing candidate names."""
    heroes = snapshot.heroes
    names = tuple(sorted(hero.name for hero in heroes.heroes))
    selected = tuple(
        hero.name for hero in heroes.heroes if hero.hero_id == heroes.selected_hero
    )
    selection_matches = (
        heroes.selected_hero is None
        if selected_name is None
        else selected == (selected_name,) and names.count(selected_name) == 1
    )
    return (
        snapshot.player.player_index == player_index
        and heroes.player_index == player_index,
        names == tuple(sorted(hero_names)),
        selection_matches,
    )


def compare_army_types(
    hero: CandidateHeroState, expected: tuple[str | None, ...]
) -> tuple[bool, ...]:
    """Unknown occupied slots never match, including expected empty slots."""
    if len(expected) != 7:
        raise ValueError("Expected seven army slots")
    return tuple(
        name is None
        if stack is None
        else name is not None and candidate_creature_name(stack.creature_id) == name
        for stack, name in zip(hero.attributes.army, expected, strict=True)
    )


# UI labels for the six observed Rampart construction bits.
TOWN_BUILDINGS = {
    "Blacksmith": 0,
    "Town Hall": 11,
    "City Hall": 12,
    "Mage Guild Level 1": 48,
    "Tavern": 53,
    "Marketplace": 62,
}


def compare_town(
    town: CandidateTown,
    counts: tuple[int, ...] | None,
    types: tuple[str | None, ...] | None,
    recruitment: tuple[int, ...] | None,
    buildings: dict[str, bool],
) -> tuple[bool | None, ...]:
    """Compare candidate fields; building observations are Rampart-only."""
    actual_counts = tuple(0 if s is None else s.count for s in town.garrison)
    type_flags = (
        (None,) * 7
        if types is None
        else tuple(
            name is None
            if stack is None
            else name is not None and candidate_creature_name(stack.creature_id) == name
            for stack, name in zip(town.garrison, types, strict=True)
        )
    )
    return (
        None if counts is None else actual_counts == counts,
        *type_flags,
        None if recruitment is None else town.recruitment == recruitment,
        *(
            (bit in town.building_bits) == buildings[label]
            if label in buildings
            else None
            for label, bit in TOWN_BUILDINGS.items()
        ),
    )
