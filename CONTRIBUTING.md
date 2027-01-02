# Contributing

## Local development

Run these checks from the repository root before opening a pull request:

```sh
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest
```

The CI workflow runs the same checks on Python 3.12 and 3.13.

## Repository layout

| Path | Purpose |
| --- | --- |
| `src/h3lens/parser/` | Container validation and experimental binary decoders |
| `src/h3lens/catalog/` | Creature reference data |
| `src/h3lens/export/` | Draft snapshot model, schema and serializer |
| `tools/` | Local research diagnostics |
| `tests/` | Synthetic fixtures and regression tests |
| `docs/` | Format notes, contract and verification requirements |

## Research tools

Use only saves you are authorized to inspect. The tools accept local files, do not modify them, and emit aggregate diagnostics rather than game-state JSON.

```sh
uv run --locked python tools/check_corpus.py /path/to/saves
uv run --locked python tools/audit_checksums.py /path/to/saves
uv run --locked python tools/check_ui.py /path/to/save.GM1 /path/to/observations.json
```

The UI comparison expects a manually recorded observation object (see `validate_observations` in `tools/check_ui.py`). A successful comparison is evidence for the compared fields only.

## Changes and evidence

- Make focused changes with tests for normal, malformed and ambiguous inputs.
- Record format findings with the relevant version, offsets, method, evidence and remaining uncertainties.
- Distinguish synthetic tests, user-reported measurements and independently reproduced results.
- Do not commit real saves, raw dumps, screenshots containing private game state, or protected game assets.
- Preserve third-party licensing and provenance. Do not relax the [verification boundary](docs/VERIFICATION.md) to make unsupported saves pass.

See [project standards](PROJECT_STANDARD.md) for engineering and publication constraints.
