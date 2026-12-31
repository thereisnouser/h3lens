import pytest

from h3lens.catalog.creatures import candidate_creature_name


@pytest.mark.parametrize(
    "creature_id,name",
    [(56, "Skeleton"), (57, "Skeleton Warrior"), (58, "Walking Dead"), (60, "Wight")],
)
def test_known_candidate(creature_id: int, name: str) -> None:
    assert candidate_creature_name(creature_id) == name


@pytest.mark.parametrize("creature_id", [-1, 59, 0xFFFFFFFF])
def test_unmapped_candidate(creature_id: int) -> None:
    assert candidate_creature_name(creature_id) is None
