import copy
import json
from pathlib import Path

import jsonschema
import pytest

from h3lens.export.semantics import validate_hero_selection

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def validator():
    schema = json.loads(
        (ROOT / "src/h3lens/export/own-state-v1.schema.json").read_text()
    )
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


@pytest.fixture
def snapshot():
    return json.loads((ROOT / "tests/fixtures/own-state-v1.synthetic.json").read_text())


def test_valid_snapshot(validator, snapshot):
    validator.validate(snapshot)


@pytest.mark.parametrize(
    "path,value",
    [
        (("schema_version",), "2.0"),
        (("player", "index"), 8),
        (("player", "index"), True),
        (("player", "resources", "gold"), -1),
        (("player", "heroes", 0, "army"), []),
        (("player", "heroes", 0, "army", 0, "count"), 0),
        (("player", "heroes", 0, "army", 0, "creature_id"), 4294967295),
        (("player", "hidden_state"), {}),
    ],
)
def test_invalid_snapshot(validator, snapshot, path, value):
    invalid = copy.deepcopy(snapshot)
    target = invalid
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    with pytest.raises(jsonschema.ValidationError):
        validator.validate(invalid)


def validate_draft(validator, snapshot):
    validator.validate(snapshot)
    player = snapshot["player"]
    validate_hero_selection(player["heroes"], player["selected_hero_id"])


def test_combined_valid_snapshot(validator, snapshot):
    validate_draft(validator, snapshot)


def test_combined_duplicate_hero(validator, snapshot):
    snapshot["player"]["heroes"].append(copy.deepcopy(snapshot["player"]["heroes"][0]))
    with pytest.raises(ValueError, match="Duplicate hero ID"):
        validate_draft(validator, snapshot)


def test_combined_missing_selection(validator, snapshot):
    snapshot["player"]["selected_hero_id"] = 77
    with pytest.raises(ValueError, match="Selected hero is absent"):
        validate_draft(validator, snapshot)


def test_combined_structure_first(validator, snapshot):
    snapshot["player"]["heroes"] = [{"id": []}]
    with pytest.raises(jsonschema.ValidationError):
        validate_draft(validator, snapshot)
