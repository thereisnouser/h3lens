# H3Lens

A read-only save-file parser for Heroes III: Horn of the Abyss (HotA), intended for post-game analysis and learning.

H3Lens aims to turn the information available to a player into structured JSON without modifying saves or exposing hidden game state.

**Status:** early development. The research tools are usable, but save-to-JSON export is not implemented. The initial target is HotA 1.8.1 single-player scenario saves.

## Getting started

Install [uv](https://docs.astral.sh/uv/) and use Python 3.12 or 3.13.

```sh
git clone https://github.com/thereisnouser/h3lens.git
cd h3lens
uv sync --locked
uv run --locked pytest
```

To inspect a directory of your own local saves:

```sh
uv run --locked python tools/check_corpus.py /path/to/saves
```

The tool reports aggregate parsing results and checks that the inputs remain unchanged. It does not export game state. Keep real saves outside the repository.

## What works today

- Bounded container inspection and experimental parsing of player resources, hero rosters, attributes and armies.
- Experimental town record discovery.
- Local corpus, checksum and UI comparison tools.
- A draft JSON schema with synthetic fixtures and validation tests.

The observed HotA saves do not pass standard gzip CRC validation. The checksum contract, ownership and fog-of-war semantics still need verification before export can be enabled.

## Documentation

- [Contributing](CONTRIBUTING.md) — development setup and repository layout
- [Roadmap](ROADMAP.md) — current status, next tasks and release goals
- [Save format notes](docs/SAVE_FORMAT.md) — observed binary layouts
- [Verification](docs/VERIFICATION.md) — draft contract, research tools and test scenarios

## License

[MIT](LICENSE). The creature reference catalog uses data from [h3sed](https://github.com/suurjaak/h3sed); see its [license notice](docs/H3SED_LICENSE.md).

H3Lens is an independent project and is not affiliated with the game developers.
