import copy
import json
from pathlib import Path

import pytest

jsonschema = pytest.importorskip("jsonschema")

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def validator():
    schema = json.loads((ROOT / "schemas/own-state-v1.schema.json").read_text())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


@pytest.fixture
def snapshot():
    return json.loads(
        (ROOT / "tests/fixtures/own-state-v1.synthetic.json").read_text()
    )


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
