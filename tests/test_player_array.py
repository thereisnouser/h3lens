import pytest

from h3lens.parser.errors import DecodeError
from h3lens.parser.player_array import locate_candidate_player_array


def fixture() -> bytes:
    active = bytes(24) + b"\xff" * 72 + bytes(53)
    inactive = b"\xff" * 22 + bytes(1) + b"\xff" * 73 + bytes(53)
    return bytes(11) + b"\x01" + active + inactive * 4 + active + inactive * 2


def test_sparse_slots() -> None:
    assert locate_candidate_player_array(b"header" + fixture()) == 18


def test_array_at_exact_end() -> None:
    assert locate_candidate_player_array(fixture()) == 12


def test_ambiguous_arrays() -> None:
    with pytest.raises(DecodeError, match="Ambiguous"):
        locate_candidate_player_array(fixture() * 2)


@pytest.mark.parametrize("data", [b"", fixture()[1:], fixture()[:-1]])
def test_missing_or_truncated(data: bytes) -> None:
    with pytest.raises(DecodeError, match="not found"):
        locate_candidate_player_array(data)


def test_invalid_slot_marker() -> None:
    data = bytearray(fixture())
    data[12 + 7 * 149 + 25] = 0
    with pytest.raises(DecodeError, match="not found"):
        locate_candidate_player_array(bytes(data))


@pytest.mark.parametrize("value", [1, 2])
def test_observed_prefix_values(value: int) -> None:
    data = bytearray(fixture())
    data[11] = value
    assert locate_candidate_player_array(bytes(data)) == 12


@pytest.mark.parametrize("value", [0, 3, 255])
def test_unobserved_prefix_values(value: int) -> None:
    data = bytearray(fixture())
    data[11] = value
    with pytest.raises(DecodeError, match="not found"):
        locate_candidate_player_array(bytes(data))


def test_ambiguous_different_prefix_values() -> None:
    second = bytearray(fixture())
    second[11] = 2
    with pytest.raises(DecodeError, match="Ambiguous"):
        locate_candidate_player_array(fixture() + bytes(second))


@pytest.mark.parametrize("count", [0, 1, 2, 3, 4, 72])
def test_variable_town_list(count: int) -> None:
    data = bytearray(fixture())
    data[12 + 22] = count
    data[12 + 24 : 12 + 24 + count] = bytes(range(count))
    assert locate_candidate_player_array(bytes(data)) == 12


@pytest.mark.parametrize(
    ("count", "ids"), [(73, b""), (2, b"\x03\x03"), (2, b"\x03\xff"), (0, b"\x03")]
)
def test_invalid_town_list(count: int, ids: bytes) -> None:
    data = bytearray(fixture())
    data[12 + 22] = count
    data[12 + 24 : 12 + 24 + len(ids)] = ids
    with pytest.raises(DecodeError, match="not found"):
        locate_candidate_player_array(bytes(data))
