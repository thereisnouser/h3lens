"""Compare one authorized local save against manually recorded UI observations."""

import argparse
import json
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("save", type=Path)
    parser.add_argument("observations", type=Path)
    args = parser.parse_args(argv)
    try:
        expected = json.loads(args.observations.read_text(encoding="utf-8"))
        snapshot = decode_candidate_snapshot(read_research_container(args.save).data)
        observations = expected["heroes"]
        names = tuple(item["name"] for item in observations)
        if len(set(names)) != len(names):
            raise ValueError("Ambiguous observations")
        flags = list(compare_resources(snapshot, tuple(expected["resources"])))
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
    except (OSError, SaveError, ValueError, KeyError, TypeError):
        print("Comparison failed; no candidate values exported.")
        return 1
    print(f"Checks: {len(flags)}")
    print(f"Matches: {sum(flags)}")
    print(f"Mismatches: {len(flags) - sum(flags)}")
    print("Research diagnostics only; export is not authorized.")
    return int(not all(flags))


if __name__ == "__main__":
    raise SystemExit(main())
