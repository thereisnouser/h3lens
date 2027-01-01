"""Serialize draft DTOs for synthetic contract tests, not verified saves."""

import json
from collections.abc import Callable

from h3lens.export.model import GameSnapshot, HeroSnapshot
from h3lens.export.semantics import validate_hero_selection


def _project_hero(hero: HeroSnapshot) -> dict[str, object]:
    skills = hero.primary_skills
    return {
        "id": hero.id,
        "name": hero.name,
        "experience": hero.experience,
        "mana": hero.mana,
        "movement": hero.movement,
        "max_movement": hero.max_movement,
        "primary_skills": {
            "attack": skills.attack,
            "defense": skills.defense,
            "spell_power": skills.spell_power,
            "knowledge": skills.knowledge,
        },
        "army": [
            None
            if stack is None
            else {"creature_id": stack.creature_id, "count": stack.count}
            for stack in hero.army
        ],
    }


def serialize_draft(
    snapshot: GameSnapshot, *, validate_structure: Callable[[object], None]
) -> str:
    """Return deterministic JSON without granting export authorization."""
    player = snapshot.player
    resources = player.resources
    payload = {
        "schema_version": snapshot.schema_version,
        "player": {
            "index": player.index,
            "resources": {
                "wood": resources.wood,
                "mercury": resources.mercury,
                "ore": resources.ore,
                "sulfur": resources.sulfur,
                "crystal": resources.crystal,
                "gems": resources.gems,
                "gold": resources.gold,
            },
            "selected_hero_id": player.selected_hero_id,
            "heroes": [_project_hero(hero) for hero in player.heroes],
        },
    }
    validate_structure(payload)
    validate_hero_selection(payload["player"]["heroes"], player.selected_hero_id)
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, allow_nan=False)
