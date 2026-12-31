"""Partial research catalog; not an export authorization."""

from types import MappingProxyType

# Cross-reference: h3sed metadata.py; in-game verification remains pending
CATALOG_REVISION = "research-1"
_CREATURES = MappingProxyType(
    {
        56: "Skeleton",
        57: "Skeleton Warrior",
        58: "Walking Dead",
        60: "Wight",
    }
)


def candidate_creature_name(creature_id: int) -> str | None:
    """Return a known candidate name without inventing unknown names."""
    return _CREATURES.get(creature_id)
