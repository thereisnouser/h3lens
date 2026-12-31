# Project standard

Version 0.1.1 | 2026-12-31

## Goal and constraints

- Export only player-accessible game state to versioned JSON for strategic analysis in ChatGPT.
- Read save files locally and never change them. No save writer, game process injection, protection bypass, gameplay automation, or hidden information export.
- Use one repository and an independent, focused parser; do not fork or incorporate the unlicensed mkalinowski2/h3save-parser.
- Use MIT-licensed h3sed as a research reference; reuse code only when justified, with original copyright and license notices preserved and provenance documented. Do not copy its game artwork or unrelated editor functionality.
- Unknown or ambiguous visibility, ownership or semantic interpretation must fail closed: omit unverifiable fields or fail the export explicitly. No unfiltered raw dump, even in diagnostics.

## Proposed implementation boundaries

`src/h3lens/parser/` — save container, format identification and verified decoding.
`src/h3lens/visibility/` — explicit perspective and allowlisted player-visible projection.
`src/h3lens/export/` — stable, versioned JSON contract.
`src/h3lens/cli.py` — local CLI orchestration.

These are logical boundaries, not a requirement to create unnecessary modules. No UI, server, database, AI API, or plug-in framework in MVP.

## Licensing and publication

- H3Lens is a public, MIT-licensed project. The license covers original H3Lens contributions; third-party code retains its own license and copyright notices.
- Review provenance before importing any external code or assets. Never publish real saves, raw dumps, credentials, hidden state, or personal data, including in issues and pull requests.

## Engineering workflow

- Python 3.12+, uv, Ruff, pytest; use a committed lockfile once packaging begins. Target Windows first and keep portable paths. CI with GitHub Actions when tests exist.
- Inspect existing code, actual binary samples, source contracts and documented evidence before modifying anything. Treat unsupported assumptions as hypotheses.
- Prefer minimal cohesive changes, typed boundaries, explicit errors and focused tests. Do not mask parse failures with fabricated or default values.
- Document the observed format (version, offsets, sizes, endianness, evidence, confidence) separately from guesses.
- Verify each change independently: lint, format check, tests, relevant fixtures, and manual comparison against game UI when necessary. Do not claim unrun checks.
- For every phase, perform a Senior Code Review: correctness, boundaries, error paths, version compatibility, privacy leaks, test coverage and minimality.
- Use scoped branches for implementation and descriptive commits; review before merging. No force pushes or destructive changes without explicit approval.
- Keep PROJECT_STANDARD.md, ROADMAP.md, PROGRESS.md and docs/SAVE_FORMAT.md current in GitHub; read back commits and files after writing. Record decisions, open questions and test outcomes distinctly.

## Test and data rules

Use synthetic fixtures or explicitly authorized, sanitized local samples. Never commit raw player saves, passwords, protected or hidden game-state dumps, or personal information. Track fixture provenance and version. Reject unsupported/protected formats without attempting to unlock them. Confirm original save hash is unchanged for integration tests.

Visibility regression: changing hidden objects, enemy state or undiscovered territory must not change the player-visible snapshot (including metadata). Verify against controlled before/after in-game observations, with another player perspective where relevant.

## Definition of done

Requirement fulfilled, tests and checks run, output contract verified against known in-game state, no leakage or save modification, documents updated, reviewed commit recorded. Unknown support remains explicitly unsupported.
