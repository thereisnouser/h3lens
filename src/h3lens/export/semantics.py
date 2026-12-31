"""Semantic checks for structurally validated draft snapshots."""

from collections.abc import Mapping, Sequence


def validate_hero_selection(
    heroes: Sequence[Mapping[str, object]], selected_hero_id: int | None
) -> None:
    """Check roster consistency after structural validation."""
    ids = {hero["id"] for hero in heroes}
    if len(ids) != len(heroes):
        raise ValueError("Duplicate hero ID")
    if selected_hero_id is not None and selected_hero_id not in ids:
        raise ValueError("Selected hero is absent from roster")
