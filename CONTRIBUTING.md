# Contributing

## Local development

Use Python 3.12 or 3.13 and [uv](https://docs.astral.sh/uv/). From the repository root:

```sh
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest
```

CI runs these checks on Linux with both Python versions. Windows is the primary target for local game integration.

## Project layout

| Path | Purpose |
| --- | --- |
| `src/h3lens/parser/` | Container validation, binary decoding and candidate state |
| `src/h3lens/catalog/` | Creature reference data |
| `src/h3lens/export/` | Draft snapshot model, schema and serializer |
| `tools/` | Read-only research diagnostics |
| `tests/` | Synthetic fixtures and regression tests |
| `docs/` | Format reference and verification contract |

The verified player projection and local export CLI will connect the parser and serializer when the verification requirements are met. No UI, service, database or plugin framework is needed for the first release.

## Changes

- Start with the [roadmap](ROADMAP.md) and [format notes](docs/SAVE_FORMAT.md). Check the implementation and tests before changing a decoder.
- Keep changes focused; cover malformed, missing, ambiguous and unsupported inputs. Do not invent defaults for unknown fields.
- Use a branch and descriptive commits; review changes and run the checks before merging. Do not force-push or rewrite shared history.
- Record newly observed layouts in the format notes, with version, offset, type, evidence and limitations. Update the roadmap when priorities, blockers or completion status change. Keep detailed experiment history in commits and pull requests.
- Distinguish synthetic tests, independently reproduced results and externally reported measurements. Record the revision and commands used for real-save validation.

## Research and publication

The parser is independent and read-only. Do not add save editing, game-process injection, protection bypass, gameplay automation or hidden-state export. Unknown ownership or visibility must fail closed.

Use synthetic fixtures or local, authorized saves. Never commit real saves, private screenshots, raw dumps, hidden-state values, credentials or protected game assets. Keep third-party notices and provenance; h3sed is an MIT-licensed reference, not an editor dependency. Do not incorporate unlicensed parser code.

See [verification](docs/VERIFICATION.md) for local diagnostic commands, test scenarios and release criteria.
