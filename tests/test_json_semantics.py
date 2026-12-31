import pytest

from h3lens.export.semantics import validate_hero_selection


@pytest.mark.parametrize(
    "heroes,selected",
    [([], None), ([{"id": 69}], None), ([{"id": 69}], 69)],
)
def test_valid_selection(heroes, selected):
    validate_hero_selection(heroes, selected)


@pytest.mark.parametrize(
    "heroes,selected",
    [
        ([], 69),
        ([{"id": 69}], 77),
        ([{"id": 69}, {"id": 69}], None),
        ([{"id": 69}, {"id": 69}], 69),
    ],
)
def test_invalid_selection(heroes, selected):
    with pytest.raises(ValueError):
        validate_hero_selection(heroes, selected)
