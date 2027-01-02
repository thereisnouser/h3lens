# Verification

## Export boundary

Only independently verified player-accessible fields may enter the public snapshot.

- A valid container must meet the supported format's integrity contract. The research reader, which reports a CRC mismatch, is not a substitute for strict validation.
- Establish the active player and record ownership independently; matching candidate indices alone is insufficient. Reject ambiguous or unsupported input, including protected formats.
- Use an explicit field allowlist and verify the actual visibility of each field. Never emit raw bytes, private state, paths or metadata derived from hidden information, including diagnostics.
- No unchecked constructor or caller-supplied flag can turn a candidate into verified data. Keep the research model separate from the public serializer until verification succeeds.

Regression tests should cover malformed/truncated containers, oversized inputs, unknown versions, duplicate records, invalid references and ambiguous perspective. Changes to unrelated or hidden state must leave the exported snapshot identical. Include controlled real-save UI comparison and an unchanged-input hash check.

## Draft JSON contract

The [schema](../src/h3lens/export/own-state-v1.schema.json) and [synthetic example](../tests/fixtures/own-state-v1.synthetic.json) are the reference for draft version 1.0. This is not a released API.

The initial own-state contract covers player index, resources, selected hero, hero identity, verified numeric attributes and ordered army slots. Extend it to towns and accessible map data only with supporting evidence.

All defined keys are required; reject extra properties. Numeric values are integers, not booleans or strings; follow the schema ranges and enforce exact integer types at the application boundary. Hero IDs are unique; a selected ID must refer to a roster member. Empty army slots are null; occupied slots contain a validated creature ID and positive count. Preserve all seven positions. Do not infer level, date, maximum mana or other unverified fields, or invent names for unmapped creature IDs.

## Local diagnostics

From the repository root, after `uv sync --locked`:

```sh
uv run --locked python tools/check_corpus.py /path/to/saves
uv run --locked python tools/audit_checksums.py /path/to/saves
uv run --locked python tools/check_ui.py /path/to/save.GM1 /path/to/observations.json
```

The directory tools inspect immediate .GM1/.GM2 files only. GM2 is useful for perspective research, not a supported release mode. These commands produce aggregate results, not game state. A passing research check is not an integrity or export guarantee.

Observation files are UTF-8 JSON, limited to 64 KiB; duplicate object keys are rejected. Use the [UI observation example](../tests/fixtures/ui-observation.synthetic.json) as a template and replace values with independent observations from the game, never with parser output. Resources are ordered wood, mercury, ore, sulfur, crystal, gems, gold. Primary skills are attack, defense, spell power, knowledge. Army arrays contain seven positions; counts of zero require a null type. Use null only for unavailable numeric hero fields (experience, mana, movement or maximum movement); a null selected name means no selected hero. Unobserved checks are reported separately from matches; missing required keys or mismatches fail.

## Controlled scenarios

Create original local scenarios in the HotA map editor. Use an unprotected small surface map with flat terrain, a human starting town and hero, and a second player placed away from the test area. Keep variants small enough to perform the relevant action on day 1. Save immediately before and after each action; avoid ending the turn or changing unrelated state unless it is the action under test. Record the HotA version, map dimensions/layers, active color, UI observations and local filenames; keep the saves and screenshots outside the public repo.

| Scenario | Action and expected comparison |
| --- | --- |
| Container | Save the same position twice under different names; repeat after moving a hero. Compare stream structure, trailer words and unchanged input hashes. Distinct inputs with shared trailer words are evidence against candidate checksum explanations, not proof of a replacement algorithm. |
| Resources and heroes | Exchange resources or recruit a second hero; save after selecting each hero. Compare all resource values, roster, selection, hero attributes and army order with the UI. Include a no-action resave. |
| Towns | Start with one owned town; build one structure and recruit two unit types into its garrison. Check name, resources, garrison positions and recruit pool changes. Repeat with two starting towns and capture a nearby unguarded neutral town. Capturing it should add exactly one owned town; other owned records should remain stable. |
| Perspective | Use nonconsecutive Red/Purple player slots and a Hot Seat pair saved during each player's turn. Verify active color independently of the human flag and ensure a player cannot acquire another player's private records. |
| Visibility | Move a hero one controlled step in each direction on Small/Medium/Large maps; compare revealed cells with the minimap and a no-action control. Repeat for another player color, and then a map with underground. Separate exploration from current visibility; test changes to unseen enemy data with the selected player's UI unchanged. |

Use synthetic records to reproduce decoder boundaries and negative cases without the game; use actual saves for format and UI validation. Do not publish raw samples. When a local corpus is available, record the revision, sample count, commands, aggregate matches/mismatches/skips, and before/after hash results in the relevant PR. A local manifest can identify files by hash; publish only non-sensitive evidence.

The older [research log and corrections](https://github.com/thereisnouser/h3lens/blob/e4f0292f102439350ada6900405867f08b8d9406/PROGRESS.md) preserve the history. Unsubstantiated execution claims are not validation evidence. See [format notes](SAVE_FORMAT.md) for current hypotheses and [roadmap](../ROADMAP.md) for open release gates.
