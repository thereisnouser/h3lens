import importlib.util
import zlib
from pathlib import Path
from struct import pack

import pytest

from h3lens.parser.research_container import OBSERVED_HEADER

SPEC = importlib.util.spec_from_file_location(
    "audit_checksums",
    Path(__file__).resolve().parents[1] / "tools" / "audit_checksums.py",
)
assert SPEC is not None and SPEC.loader is not None
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)


def sample(data: bytes, checksum: int) -> bytes:
    compressor = zlib.compressobj(wbits=-zlib.MAX_WBITS)
    payload = compressor.compress(data) + compressor.flush()
    return OBSERVED_HEADER + payload + pack("<II", checksum, len(data))


def scenario(suffix: bytes) -> bytes:
    return b"H3SVG" + bytes(3) + bytes([44]) + bytes(3) + bytes([11]) + suffix


@pytest.mark.parametrize("index", range(5))
def test_checksum_hypotheses(index: int) -> None:
    data = scenario(b"example")
    raw = sample(data, 0)
    crc = zlib.crc32(data)
    checksums = (
        crc,
        zlib.crc32(raw[10:-8]),
        zlib.adler32(data),
        crc ^ 0xFFFFFFFF,
        zlib.crc32(data, 0xFFFFFFFF),
    )
    assert audit.checksum_flags(sample(data, checksums[index]), data)[index]


def test_shared_checksum(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    for name, suffix in (("a", b"a"), ("b", b"b"), ("c", b"a")):
        (tmp_path / f"{name}.GM1").write_bytes(sample(scenario(suffix), 0))
    assert audit.main([str(tmp_path)]) == 0
    output = capsys.readouterr().out
    assert "Accepted: 3" in output
    assert "Stored checksums shared by distinct decoded inputs: 1" in output
    assert "Unchanged inputs: 3" in output


def test_invalid_sample(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "bad.GM1").write_bytes(b"invalid")
    assert audit.main([str(tmp_path)]) == 1
    assert "Errors: 1" in capsys.readouterr().out
