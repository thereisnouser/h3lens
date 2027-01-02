import importlib.util
import json
from pathlib import Path

import pytest

from h3lens.parser.errors import DecodeError
from h3lens.parser.hero_decoder import CandidateArmyStack, CandidateHeroAttributes
from h3lens.parser.hero_state import CandidateHeroState, CandidatePlayerHeroes
from h3lens.parser.player_state import CandidatePlayerState
from h3lens.parser.research_container import ResearchContainer
from h3lens.parser.resources import Resources
from h3lens.parser.snapshot import CandidateSnapshot
from h3lens.parser.town_state import (
    CandidatePlayerTowns,
    CandidateTown,
    CandidateTownStack,
)

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "check_ui.py"
spec = importlib.util.spec_from_file_location("check_ui", SCRIPT)
assert spec is not None and spec.loader is not None
ui = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ui)


@pytest.fixture
def inputs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> list[str]:
    save = tmp_path / "sample.GM1"
    save.write_bytes(b"sample")
    expected = tmp_path / "observations.json"
    expected.write_text(
        json.dumps(
            {
                "player_index": 0,
                "resources": [20, 10, 20, 10, 10, 10, 17500],
                "selected_name": None,
                "heroes": [],
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(
        ui, "read_research_container", lambda path: ResearchContainer(b"", False)
    )
    monkeypatch.setattr(
        ui,
        "decode_candidate_snapshot",
        lambda data: CandidateSnapshot(
            CandidatePlayerState(0, Resources(20, 10, 20, 10, 10, 10, 17500)),
            CandidatePlayerHeroes(0, None, ()),
            CandidatePlayerTowns(0, ()),
        ),
    )
    return [str(save), str(expected)]


def test_success(inputs: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    assert ui.main(inputs) == 0
    output = capsys.readouterr().out
    assert "Checks: 10" in output
    assert "Matches: 10" in output
    assert "17500" not in output
    assert Path(inputs[0]).read_bytes() == b"sample"


@pytest.mark.parametrize("value", [True, -1, 1.0, "1"])
def test_invalid_resource(
    inputs: list[str], capsys: pytest.CaptureFixture[str], value: object
) -> None:
    path = Path(inputs[1])
    expected = json.loads(path.read_text(encoding="utf-8"))
    expected["resources"][0] = value
    path.write_text(json.dumps(expected), encoding="utf-8")
    assert ui.main(inputs) == 1
    assert "Comparison failed" in capsys.readouterr().out


def test_mismatch(inputs: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    path = Path(inputs[1])
    expected = json.loads(path.read_text(encoding="utf-8"))
    expected["resources"][-1] = 0
    path.write_text(json.dumps(expected), encoding="utf-8")
    assert ui.main(inputs) == 1
    output = capsys.readouterr().out
    assert "Mismatches: 1" in output
    assert "17500" not in output


def test_invalid_json(inputs: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    Path(inputs[1]).write_text("invalid", encoding="utf-8")
    assert ui.main(inputs) == 1
    assert "Comparison failed" in capsys.readouterr().out


@pytest.mark.parametrize("fail", [False, True])
def test_changed_save(
    inputs: list[str],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    fail: bool,
) -> None:
    def read(path: Path) -> ResearchContainer:
        path.write_bytes(b"changed")
        if fail:
            raise DecodeError("private diagnostic")
        return ResearchContainer(b"", False)

    monkeypatch.setattr(ui, "read_research_container", read)
    assert ui.main(inputs) == 1
    output = capsys.readouterr().out
    assert "Comparison failed" in output
    assert "private diagnostic" not in output
    assert "Matches:" not in output


@pytest.mark.parametrize(
    ("movement", "matches", "mismatches", "skipped", "status"),
    [(1068, 24, 0, 0, 0), (None, 23, 0, 1, 0), (0, 23, 1, 0, 1)],
)
def test_hero_success(
    inputs: list[str],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    movement: int | None,
    matches: int,
    mismatches: int,
    skipped: int,
    status: int,
) -> None:
    path = Path(inputs[1])
    expected = json.loads(path.read_text(encoding="utf-8"))
    expected["selected_name"] = "Example Hero"
    expected["heroes"] = [
        {
            "name": "Example Hero",
            "experience": 62,
            "mana": 10,
            "movement": movement,
            "max_movement": 1500,
            "primary_skills": [1, 2, 2, 1],
            "army_counts": [24, 0, 0, 0, 0, 0, 0],
            "army_types": ["Skeleton", None, None, None, None, None, None],
        }
    ]
    path.write_text(json.dumps(expected), encoding="utf-8")
    hero = CandidateHeroState(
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
    monkeypatch.setattr(
        ui,
        "decode_candidate_snapshot",
        lambda data: CandidateSnapshot(
            CandidatePlayerState(0, Resources(20, 10, 20, 10, 10, 10, 17500)),
            CandidatePlayerHeroes(0, 69, (hero,)),
            CandidatePlayerTowns(0, ()),
        ),
    )
    assert ui.main(inputs) == status
    output = capsys.readouterr().out
    assert f"Matches: {matches}" in output
    assert f"Mismatches: {mismatches}" in output
    assert f"Skipped: {skipped}" in output
    assert "Example Hero" not in output
    assert "Skeleton" not in output


def test_documented_observation_example() -> None:
    path = Path(__file__).resolve().parent / "fixtures/ui-observation.synthetic.json"
    ui.validate_observations(json.loads(path.read_text(encoding="utf-8")))


@pytest.mark.parametrize(
    "raw",
    [
        b'{"player_index":0,"player_index":1}',
        b'{"heroes":[{"name":"one","name":"two"}]}',
        b" " * (ui.OBSERVATION_LIMIT + 1),
        b"[" * 2000 + b"]" * 2000,
        b"\xff",
    ],
)
def test_rejects_invalid_observation_input(
    inputs: list[str], capsys: pytest.CaptureFixture[str], raw: bytes
) -> None:
    Path(inputs[1]).write_bytes(raw)
    assert ui.main(inputs) == 1
    assert (
        capsys.readouterr().out == "Comparison failed; no candidate values exported.\n"
    )


def test_observation_limit_inclusive(tmp_path: Path) -> None:
    path = tmp_path / "observations.json"
    path.write_bytes(b"{}" + b" " * (ui.OBSERVATION_LIMIT - 2))
    assert ui.read_observations(path) == {}


@pytest.mark.parametrize("raw", [b'{"key":1,"key":2}', b'{"outer":{"key":1,"key":2}}'])
def test_duplicate_observation_keys(raw: bytes, tmp_path: Path) -> None:
    path = tmp_path / "observations.json"
    path.write_bytes(raw)
    with pytest.raises(ValueError, match="Duplicate observation key"):
        ui.read_observations(path)


@pytest.mark.parametrize("stock,status", [(14, 0), (13, 1)])
def test_town_observations(
    inputs: list[str],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    stock: int,
    status: int,
) -> None:
    path = Path(inputs[1])
    expected = json.loads(path.read_text(encoding="utf-8"))
    expected["towns"] = [
        {
            "name": "Example Town",
            "garrison_counts": [24, 0, 0, 0, 0, 0, 0],
            "garrison_types": ["Skeleton", None, None, None, None, None, None],
            "recruitment": [stock, 8, 0, 0, 0, 0, 0],
            "buildings": {"Blacksmith": True, "Tavern": False},
        }
    ]
    path.write_text(json.dumps(expected), encoding="utf-8")
    town = CandidateTown(
        2,
        "Example Town",
        (CandidateTownStack(56, 24),) + (None,) * 6,
        (14, 8, 0, 0, 0, 0, 0),
        (0,),
    )
    monkeypatch.setattr(
        ui,
        "decode_candidate_snapshot",
        lambda data: CandidateSnapshot(
            CandidatePlayerState(0, Resources(20, 10, 20, 10, 10, 10, 17500)),
            CandidatePlayerHeroes(0, None, ()),
            CandidatePlayerTowns(0, (town,)),
        ),
    )
    assert ui.main(inputs) == status
    output = capsys.readouterr().out
    assert "Checks: 27" in output
    assert f"Mismatches: {status}" in output
    assert "Skipped: 4" in output
    assert "Example Town" not in output
    assert "Skeleton" not in output


@pytest.mark.parametrize("towns", [None, {}, [None], [{"name": "Town"}]])
def test_invalid_town_observations(towns: object) -> None:
    with pytest.raises(ValueError):
        ui.validate_towns(towns)


@pytest.mark.parametrize("present", [True, False])
def test_partial_town_observation(
    inputs: list[str],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    present: bool,
) -> None:
    path = Path(inputs[1])
    expected = json.loads(path.read_text(encoding="utf-8"))
    expected["towns"] = [
        {
            "name": "Example Town",
            "garrison_counts": None,
            "garrison_types": None,
            "recruitment": None,
            "buildings": {"Blacksmith": True},
        }
    ]
    path.write_text(json.dumps(expected), encoding="utf-8")
    town = CandidateTown(2, "Example Town", (None,) * 7, (0,) * 7, (0,))
    monkeypatch.setattr(
        ui,
        "decode_candidate_snapshot",
        lambda data: CandidateSnapshot(
            CandidatePlayerState(0, Resources(20, 10, 20, 10, 10, 10, 17500)),
            CandidatePlayerHeroes(0, None, ()),
            CandidatePlayerTowns(0, (town,) if present else ()),
        ),
    )
    assert ui.main(inputs) == int(not present)
    output = capsys.readouterr().out
    assert "Checks: 27" in output
    assert "Skipped: 14" in output
    assert f"Mismatches: {0 if present else 2}" in output


@pytest.mark.parametrize("owner,creature_id", [(1, 56), (0, 999999)])
def test_town_owner_or_creature_mismatch(
    inputs: list[str],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    owner: int,
    creature_id: int,
) -> None:
    path = Path(inputs[1])
    expected = json.loads(path.read_text(encoding="utf-8"))
    expected["towns"] = [
        {
            "name": "Example Town",
            "garrison_counts": [24, 0, 0, 0, 0, 0, 0],
            "garrison_types": ["Skeleton", None, None, None, None, None, None],
            "recruitment": None,
            "buildings": {},
        }
    ]
    path.write_text(json.dumps(expected), encoding="utf-8")
    town = CandidateTown(
        2,
        "Example Town",
        (CandidateTownStack(creature_id, 24),) + (None,) * 6,
        (0,) * 7,
        (),
    )
    monkeypatch.setattr(
        ui,
        "decode_candidate_snapshot",
        lambda data: CandidateSnapshot(
            CandidatePlayerState(0, Resources(20, 10, 20, 10, 10, 10, 17500)),
            CandidatePlayerHeroes(0, None, ()),
            CandidatePlayerTowns(owner, (town,)),
        ),
    )
    assert ui.main(inputs) == 1
    output = capsys.readouterr().out
    assert "Mismatches: 1" in output
    assert "Skipped: 7" in output
    assert "Example Town" not in output


@pytest.mark.parametrize(
    "changes",
    [
        {"garrison_counts": [0] * 7},
        {"garrison_types": [None] * 7},
        {"recruitment": [True] * 7},
        {"buildings": {"Blacksmith": 1}},
        {"buildings": {"Unknown building": True}},
    ],
)
def test_invalid_partial_town_observation(changes: dict[str, object]) -> None:
    town = {
        "name": "Example Town",
        "garrison_counts": None,
        "garrison_types": None,
        "recruitment": None,
        "buildings": {},
    }
    town.update(changes)
    with pytest.raises(ValueError):
        ui.validate_towns([town])


@pytest.mark.parametrize("index,status", [(0, 0), (1, 1)])
def test_town_only_observations(
    inputs: list[str],
    capsys: pytest.CaptureFixture[str],
    index: int,
    status: int,
) -> None:
    Path(inputs[1]).write_text(
        json.dumps({"player_index": index, "towns": []}), encoding="utf-8"
    )
    assert ui.main(inputs) == status
    output = capsys.readouterr().out
    assert "Checks: 2" in output
    assert f"Mismatches: {status}" in output


@pytest.mark.parametrize("index", [True, -1, 8, None])
def test_invalid_town_only_player(index: object) -> None:
    with pytest.raises(ValueError):
        ui.validate_observations({"player_index": index, "towns": []})
