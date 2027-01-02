import json
from dataclasses import FrozenInstanceError, dataclass, replace
from pathlib import Path

import jsonschema
import pytest

from h3lens.export.draft_serializer import serialize_draft
from h3lens.export.model import (
    ArmyStackSnapshot,
    GameSnapshot,
    HeroSnapshot,
    PlayerSnapshot,
    PrimarySkillsSnapshot,
    ResourceSnapshot,
)
from h3lens.export.semantics import validate_hero_selection

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def snapshot() -> GameSnapshot:
    hero = HeroSnapshot(
        id=69,
        name="Example Hero",
        experience=62,
        mana=10,
        movement=1068,
        max_movement=1500,
        primary_skills=PrimarySkillsSnapshot(1, 2, 2, 1),
        army=(ArmyStackSnapshot(56, 24), None, None, None, None, None, None),
    )
    return GameSnapshot(
        "1.0",
        PlayerSnapshot(0, ResourceSnapshot(20, 10, 20, 10, 10, 10, 17500), 69, (hero,)),
    )


def test_matches_synthetic_contract(snapshot: GameSnapshot) -> None:
    expected = json.loads(
        (ROOT / "tests/fixtures/own-state-v1.synthetic.json").read_text()
    )
    actual = json.loads(serialize_draft(snapshot))
    assert actual == expected
    schema = json.loads(
        (ROOT / "src/h3lens/export/own-state-v1.schema.json").read_text()
    )
    jsonschema.Draft202012Validator(schema).validate(actual)
    player = actual["player"]
    validate_hero_selection(player["heroes"], player["selected_hero_id"])


def test_deterministic(snapshot: GameSnapshot) -> None:
    assert serialize_draft(snapshot) == serialize_draft(snapshot)


def test_frozen_resources(snapshot: GameSnapshot) -> None:
    with pytest.raises(FrozenInstanceError):
        snapshot.player.resources.gold = 0


@dataclass(frozen=True, slots=True)
class ExtendedResources(ResourceSnapshot):
    internal_data: str = "private"


@dataclass(frozen=True, slots=True)
class ExtendedHero(HeroSnapshot):
    internal_data: str = "private"


@dataclass(frozen=True, slots=True)
class ExtendedStack(ArmyStackSnapshot):
    internal_data: str = "private"


@dataclass(frozen=True, slots=True)
class ExtendedSkills(PrimarySkillsSnapshot):
    internal_data: str = "private"


@dataclass(frozen=True, slots=True)
class ExtendedPlayer(PlayerSnapshot):
    internal_data: str = "private"


@dataclass(frozen=True, slots=True)
class ExtendedGame(GameSnapshot):
    internal_data: str = "private"


def test_extra_fields_never_project(snapshot: GameSnapshot) -> None:
    hero = snapshot.player.heroes[0]
    extended_hero = ExtendedHero(
        id=hero.id,
        name=hero.name,
        experience=hero.experience,
        mana=hero.mana,
        movement=hero.movement,
        max_movement=hero.max_movement,
        primary_skills=ExtendedSkills(1, 2, 2, 1),
        army=(ExtendedStack(56, 24), *hero.army[1:]),
    )
    extended = ExtendedGame(
        "1.0",
        ExtendedPlayer(
            0, ExtendedResources(20, 10, 20, 10, 10, 10, 17500), 69, (extended_hero,)
        ),
    )
    assert serialize_draft(extended) == serialize_draft(snapshot)


def test_projection_preserves_hero_order(snapshot: GameSnapshot) -> None:
    hero = snapshot.player.heroes[0]
    second = replace(hero, id=77)
    changed = replace(snapshot, player=replace(snapshot.player, heroes=(second, hero)))
    payload = json.loads(serialize_draft(changed))
    assert [item["id"] for item in payload["player"]["heroes"]] == [77, 69]


@pytest.mark.parametrize("gold", [-1, True, "100", 100.0])
def test_invalid_gold(snapshot: GameSnapshot, gold: object) -> None:
    resources = replace(snapshot.player.resources, gold=gold)
    changed = replace(snapshot, player=replace(snapshot.player, resources=resources))
    with pytest.raises(jsonschema.ValidationError):
        serialize_draft(changed)


def test_invalid_selected_hero(snapshot: GameSnapshot) -> None:
    changed = replace(snapshot, player=replace(snapshot.player, selected_hero_id=77))
    with pytest.raises(ValueError, match="Selected hero is absent"):
        serialize_draft(changed)


def test_invalid_version(snapshot: GameSnapshot) -> None:
    with pytest.raises(jsonschema.ValidationError):
        serialize_draft(replace(snapshot, schema_version="2.0"))


def test_invalid_army_length(snapshot: GameSnapshot) -> None:
    hero = replace(snapshot.player.heroes[0], army=())
    changed = replace(snapshot, player=replace(snapshot.player, heroes=(hero,)))
    with pytest.raises(jsonschema.ValidationError):
        serialize_draft(changed)


def test_duplicate_heroes(snapshot: GameSnapshot) -> None:
    hero = snapshot.player.heroes[0]
    changed = replace(snapshot, player=replace(snapshot.player, heroes=(hero, hero)))
    with pytest.raises(ValueError, match="Duplicate hero ID"):
        serialize_draft(changed)


@pytest.mark.parametrize("field", ["index", "selection", "experience", "count"])
def test_integral_floats_rejected(snapshot: GameSnapshot, field: str) -> None:
    player = snapshot.player
    hero = player.heroes[0]
    if field == "index":
        player = replace(player, index=0.0)
    elif field == "selection":
        player = replace(player, selected_hero_id=69.0)
    elif field == "experience":
        hero = replace(hero, experience=62.0)
        player = replace(player, heroes=(hero,))
    else:
        stack = replace(hero.army[0], count=24.0)
        hero = replace(hero, army=(stack, *hero.army[1:]))
        player = replace(player, heroes=(hero,))
    with pytest.raises(jsonschema.ValidationError):
        serialize_draft(replace(snapshot, player=player))
