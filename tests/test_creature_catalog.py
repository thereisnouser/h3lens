import pytest

from h3lens.catalog.creatures import candidate_creature_name


@pytest.mark.parametrize(
    "creature_id,name",
    [
        (0, "Pikeman"),
        (14, "Centaur"),
        (28, "Gremlin"),
        (42, "Imp"),
        (56, "Skeleton"),
        (57, "Skeleton Warrior"),
        (58, "Walking Dead"),
        (59, "Zombie"),
        (60, "Wight"),
        (70, "Troglodyte"),
        (84, "Goblin"),
        (98, "Gnoll"),
        (118, "Pixie"),
        (132, "Azure Dragon"),
        (151, "Sea Dog"),
        (153, "Nymph"),
        (172, "Mechanic"),
        (186, "Kobold"),
        (199, "Jotunn Warlord"),
    ],
)
def test_known_candidate(creature_id: int, name: str) -> None:
    assert candidate_creature_name(creature_id) == name


@pytest.mark.parametrize(
    "creature_id", [-1, 122, 124, 126, 128, 145, 150, 152, 200, 0xFFFFFFFF]
)
def test_unmapped_candidate(creature_id: int) -> None:
    assert candidate_creature_name(creature_id) is None


def test_catalog_coverage() -> None:
    names = [candidate_creature_name(creature_id) for creature_id in range(200)]
    known = [name for name in names if name is not None]
    assert len(known) == len(set(known)) == 189
