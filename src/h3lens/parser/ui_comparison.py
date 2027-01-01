"""Compare internal candidates against manually observed UI values."""

from h3lens.parser.snapshot import CandidateSnapshot


def compare_resources(
    snapshot: CandidateSnapshot, expected: tuple[int, ...]
) -> tuple[bool, ...]:
    """Return only equality flags in the UI resource order."""
    if len(expected) != 7:
        raise ValueError("Expected seven resource values")
    resources = snapshot.player.resources
    actual = (
        resources.wood,
        resources.mercury,
        resources.ore,
        resources.sulfur,
        resources.crystal,
        resources.gems,
        resources.gold,
    )
    return tuple(a == b for a, b in zip(actual, expected, strict=True))
