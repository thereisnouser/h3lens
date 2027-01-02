from struct import pack_into

import pytest

from h3lens.parser.errors import DecodeError
from h3lens.parser.town_locator import locate_candidate_town


def record(town_id: int = 4, owner: int = 0, name: bytes = b"TestTown") -> bytes:
    data = bytearray(80 + len(name))
    data[8:10] = bytes([town_id, owner])
    data[16:18] = b"\xff\xff"
    pack_into("<7I", data, 18, *([0xFFFFFFFF] * 7))
    pack_into("<H", data, 78, len(name))
    data[80:] = name
    return bytes(data)


@pytest.mark.parametrize("owner", range(8))
def test_candidate(owner: int) -> None:
    assert locate_candidate_town(b"header" + record(owner=owner), 4, owner) == 86


def test_capture() -> None:
    with pytest.raises(DecodeError, match="not found"):
        locate_candidate_town(record(owner=255), 4, 0)
    assert locate_candidate_town(record(), 4, 0) == 80


def test_ambiguous() -> None:
    with pytest.raises(DecodeError, match="Ambiguous"):
        locate_candidate_town(record() * 2, 4, 0)


@pytest.mark.parametrize(
    "data", [b"", record()[:-1], record(name=b""), record(name=b"\xff")]
)
def test_invalid_record(data: bytes) -> None:
    with pytest.raises(DecodeError, match="not found"):
        locate_candidate_town(data, 4, 0)


@pytest.mark.parametrize(("town_id", "owner"), [(-1, 0), (255, 0), (4, -1), (4, 8)])
def test_invalid_reference(town_id: int, owner: int) -> None:
    with pytest.raises(DecodeError, match="Invalid"):
        locate_candidate_town(record(), town_id, owner)


def test_inconsistent_garrison() -> None:
    data = bytearray(record())
    pack_into("<I", data, 46, 4)
    with pytest.raises(DecodeError, match="not found"):
        locate_candidate_town(bytes(data), 4, 0)


def test_occupied_garrison() -> None:
    data = bytearray(record())
    pack_into("<I", data, 18, 16)
    pack_into("<I", data, 46, 4)
    assert locate_candidate_town(bytes(data), 4, 0) == 80
