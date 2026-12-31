"""Draft contract data only; construction does not authorize export."""

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True, slots=True)
class ResourceSnapshot:
    wood: int
    mercury: int
    ore: int
    sulfur: int
    crystal: int
    gems: int
    gold: int


@dataclass(frozen=True, slots=True)
class PrimarySkillsSnapshot:
    attack: int
    defense: int
    spell_power: int
    knowledge: int


@dataclass(frozen=True, slots=True)
class ArmyStackSnapshot:
    creature_id: int
    count: int


@dataclass(frozen=True, slots=True)
class HeroSnapshot:
    id: int
    name: str
    experience: int
    mana: int
    movement: int
    max_movement: int
    primary_skills: PrimarySkillsSnapshot
    army: tuple[ArmyStackSnapshot | None, ...]


@dataclass(frozen=True, slots=True)
class PlayerSnapshot:
    index: int
    resources: ResourceSnapshot
    selected_hero_id: int | None
    heroes: tuple[HeroSnapshot, ...]


@dataclass(frozen=True, slots=True)
class GameSnapshot:
    schema_version: Literal["1.0"]
    player: PlayerSnapshot
