# Progress

Updated: 2026-12-31

## Current phase
M1 — format research. Repository organization is complete; the first reference-save experiment is complete. No production implementation yet.

## Agreed
- H3Lens is the project name; one public repository, MIT license.
- Independent read-only parser inside H3Lens, not a fork of an existing editor.
- Reference h3sed (MIT) where justified; no dependency or code reuse decision made yet.
- JSON export is limited to the selected player's accessible state. Unproven fields are excluded.
- Python, uv, Ruff, pytest, strict Senior Code Review.

## Recovered prior work
Recovered two byte-identical prototype scripts, a previously generated snapshot, and the user-provided reference save. The prototype extracts a filtered Red perspective from a temporarily patched, unlicensed third-party parser. It hard-codes the map and player, uses a heuristic candidate scan, and does not verify fog of war. Do not reuse its parser patches or adopt its output as authoritative. Neither prototype code nor save data is published.

## Verified research
- mkalinowski2/h3save-parser: no license declared; generated parser source. Do not adopt its code.
- suurjaak/h3sed: Python, MIT, v4.3 (2026-11-16); provides hero/town/faction parsing and library interface. Exact HotA 1.8.1 compatibility and visibility support remain unverified.
- Other editors considered: cysun/Heroes3Editor (C#, archived, no declared license), vlucas/homm3-savegame-editor (TypeScript, no declared license).

## M1 experiment 01 — reference-save comparison
- Installed h3sed 4.3 in an isolated research directory and used only its read API. The library detected HotA; observed header magic and version bytes are recorded in docs/SAVE_FORMAT.md.
- Standard Python gzip and zlib both rejected the reference save (CRC mismatch). h3sed reads it because its gzip reader suppresses EOF checksum validation; the stored uncompressed size agrees but CRC does not. Cause is unverified. Do not adopt permissive checksum handling as production behavior.
- Compared only the own-player projection against the earlier snapshot: map name, all resources, hero/town names and counts, hero coordinates/primary stats/level/experience/mana/army composition, and town coordinates matched. Input hash unchanged after both read experiments.
- This demonstrates cross-parser agreement for one reference sample, not full accuracy or all HotA 1.8.1 compatibility. Date/current-player detection, buildings, visibility and complete field validation remain unverified.

## Next step
Collect fresh unprotected saves with known in-game state and a controlled before/after change. Verify gzip integrity across samples and whether the observed version/record hypotheses generalize. Compare own-player fields with UI ground truth. Keep all saves and screenshots local/authorized; publish only format findings and synthetic fixtures.

## Open questions
- Exact supported container/version signatures and field layouts.
- How player perspective and explored/visible tiles are represented; which visible object fields the UI actually reveals.
- Whether h3sed code reuse is technically justified.
- Timing of the first usable release; licensing and public repository are agreed.
