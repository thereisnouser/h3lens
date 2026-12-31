import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "check_corpus.py"
spec = importlib.util.spec_from_file_location("check_corpus", SCRIPT)
assert spec is not None and spec.loader is not None
corpus = importlib.util.module_from_spec(spec)
spec.loader.exec_module(corpus)


def test_invalid_sample(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    sample = tmp_path / "sample.GM1"
    sample.write_bytes(b"invalid")
    assert corpus.main([str(tmp_path)]) == 1
    output = capsys.readouterr().out
    assert "Samples: 1" in output
    assert "Candidate snapshots: 0" in output
    assert "Unchanged inputs: 1" in output
    assert sample.read_bytes() == b"invalid"


def test_empty_directory(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as error:
        corpus.main([str(tmp_path)])
    assert error.value.code == 2


def test_io_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "sample.GM2").write_bytes(b"invalid")

    def fail(path: Path) -> bytes:
        raise OSError("unreadable")

    monkeypatch.setattr(corpus, "digest", fail)
    assert corpus.main([str(tmp_path)]) == 1
    assert "I/O errors: 1" in capsys.readouterr().out


def test_success(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from h3lens.parser.research_container import ResearchContainer

    (tmp_path / "sample.GM1").write_bytes(b"sample")
    monkeypatch.setattr(
        corpus, "read_research_container", lambda path: ResearchContainer(b"", False)
    )
    monkeypatch.setattr(corpus, "decode_candidate_snapshot", lambda data: None)
    assert corpus.main([str(tmp_path)]) == 0
    output = capsys.readouterr().out
    assert "Candidate snapshots: 1" in output
    assert "CRC matches: 0" in output


def test_changed_sample(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from h3lens.parser.research_container import ResearchContainer

    sample = tmp_path / "sample.GM1"
    sample.write_bytes(b"sample")

    def read(path: Path) -> ResearchContainer:
        path.write_bytes(b"changed")
        return ResearchContainer(b"", True)

    monkeypatch.setattr(corpus, "read_research_container", read)
    monkeypatch.setattr(corpus, "decode_candidate_snapshot", lambda data: None)
    assert corpus.main([str(tmp_path)]) == 1
    assert "Unchanged inputs: 0" in capsys.readouterr().out
