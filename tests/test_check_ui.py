import importlib.util
import json
from pathlib import Path

import pytest

from h3lens.parser.errors import DecodeError
from h3lens.parser.hero_state import CandidatePlayerHeroes
from h3lens.parser.player_state import CandidatePlayerState
from h3lens.parser.research_container import ResearchContainer
from h3lens.parser.resources import Resources
from h3lens.parser.snapshot import CandidateSnapshot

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
