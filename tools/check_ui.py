"""Compare one authorized local save against manually recorded UI observations."""

import argparse
import json
from hashlib import file_digest
from pathlib import Path

from h3lens.parser.errors import SaveError
from h3lens.parser.research_container import read_research_container
from h3lens.parser.snapshot import decode_candidate_snapshot
from h3lens.parser.ui_comparison import (
    ObservedHero,
    compare_army_types,
    compare_hero,
    compare_resources,
    compare_roster,
)


def _save_digest(path: Path) -> bytes:
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").digest()


def _integers(values: object, size: int) -> bool:
    return (
        isinstance(values, list)
        and len(values) == size
        and all(type(value) is int and value >= 0 for value in values)
    )


def validate_observations(expected: object) -> None:
    if not isinstance(expected, dict) or set(expected) != {
        "player_index",
        "resources",
        "selected_name",
        "heroes",
    }:
        raise ValueError("Invalid observation object")
    index = expected["player_index"]
    if type(index) is not int or not 0 <= index <= 7:
        raise ValueError("Invalid player index")
    if not _integers(expected["resources"], 7):
        raise ValueError("Invalid resources")
    heroes = expected["heroes"]
    if not isinstance(heroes, list) or len(heroes) > 8:
        raise ValueError("Invalid roster")
    names = set()
    for hero in heroes:
        if not isinstance(hero, dict) or set(hero) != {
            "name",
            "experience",
            "mana",
            "movement",
            "max_movement",
            "primary_skills",
            "army_counts",
            "army_types",
        }:
            raise ValueError("Invalid hero object")
        name = hero["name"]
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("Invalid hero name")
        names.add(name)
        for field in ("experience", "mana", "movement", "max_movement"):
            if hero[field] is not None and (
                type(hero[field]) is not int or hero[field] < 0
            ):
                raise ValueError("Invalid hero attribute")
        if not _integers(hero["primary_skills"], 4) or not _integers(
            hero["army_counts"], 7
        ):
            raise ValueError("Invalid skills or army counts")
        types = hero["army_types"]
        if not isinstance(types, list) or len(types) != 7:
            raise ValueError("Invalid army types")
        for name, count in zip(types, hero["army_counts"], strict=True):
            if count == 0:
                if name is not None:
                    raise ValueError("Invalid empty slot")
            elif not isinstance(name, str) or not name.strip():
                raise ValueError("Invalid occupied slot")
    selected = expected["selected_name"]
    if selected is not None and (
        not isinstance(selected, str) or selected not in names
    ):
        raise ValueError("Invalid selected hero")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("save", type=Path)
    parser.add_argument("observations", type=Path)
    args = parser.parse_args(argv)
    try:
        expected = json.loads(args.observations.read_text(encoding="utf-8"))
        validate_observations(expected)
        before = _save_digest(args.save)
        try:
            snapshot = decode_candidate_snapshot(
                read_research_container(args.save).data
            )
        finally:
            if _save_digest(args.save) != before:
                raise ValueError("Input changed")
        observations = expected["heroes"]
        names = tuple(item["name"] for item in observations)
        if len(set(names)) != len(names):
            raise ValueError("Ambiguous observations")
        flags: list[bool | None] = list(
            compare_resources(snapshot, tuple(expected["resources"]))
        )
        flags.extend(
            compare_roster(
                snapshot,
                player_index=expected["player_index"],
                hero_names=names,
                selected_name=expected["selected_name"],
            )
        )
        for item in observations:
            matches = tuple(h for h in snapshot.heroes.heroes if h.name == item["name"])
            if len(matches) != 1:
                flags.extend((False,) * 14)
                continue
            observed = ObservedHero(
                item["name"],
                item["experience"],
                item["mana"],
                item["movement"],
                item["max_movement"],
                tuple(item["primary_skills"]),
                tuple(item["army_counts"]),
            )
            flags.extend(compare_hero(matches[0], observed))
            flags.extend(compare_army_types(matches[0], tuple(item["army_types"])))
        if _save_digest(args.save) != before:
            raise ValueError("Input changed")
    except (OSError, SaveError, ValueError, KeyError, TypeError):
        print("Comparison failed; no candidate values exported.")
        return 1
    matched = flags.count(True)
    mismatched = flags.count(False)
    skipped = flags.count(None)
    print(f"Checks: {len(flags)}")
    print(f"Matches: {matched}")
    print(f"Mismatches: {mismatched}")
    print(f"Skipped: {skipped}")
    print("Research diagnostics only; export is not authorized.")
    return int(mismatched > 0 or matched == 0)


if __name__ == "__main__":
    raise SystemExit(main())
