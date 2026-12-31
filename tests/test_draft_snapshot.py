import json
from dataclasses import FrozenInstanceError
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
    schema = json.loads((ROOT / "schemas/own-state-v1.schema.json").read_text())
    jsonschema.Draft202012Validator(schema).validate(actual)
    player = actual["player"]
    validate_hero_selection(player["heroes"], player["selected_hero_id"])


def test_deterministic(snapshot: GameSnapshot) -> None:
    assert serialize_draft(snapshot) == serialize_draft(snapshot)


def test_frozen_resources(snapshot: GameSnapshot) -> None:
    with pytest.raises(FrozenInstanceError):
        snapshot.player.resources.gold = 0
