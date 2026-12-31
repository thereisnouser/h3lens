# Save format research

Status: research plan, no offsets confirmed in this repository.

Target: unprotected HotA 1.8.1 single-player scenario saves, initially the classic All for One map. Support is not yet demonstrated by H3Lens.

## Sources
- https://github.com/suurjaak/h3sed (MIT; LICENSE.md, CHANGELOG.md, src/h3sed/version/hota.py reviewed during project selection)
- https://github.com/mkalinowski2/h3save-parser (unlicensed; README and metadata reviewed for candidate assessment only; no code reuse)

The earlier experimental extraction was reported successful for player-owned entities, but must be reproduced and verified against the actual game UI. Prior format details are not yet recorded here.

## Research record template

For each field: format/version, relative or absolute offset, length/type, interpretation, evidence from controlled samples, visibility semantics, confidence, tests and provenance.

## Experiments
- Save before/after one known UI action that changes a single resource, hero, town or movement field; compare decompressed structure only once container handling is verified.
- Compare selected player perspective and UI-known values in controlled samples.
- Save before/after exploring a small region; compare candidate mask changes with exact in-game observations. Do not assume revealed tiles expose every attribute or current state.
- Establish negative controls with unrelated hidden-state changes; check no change in filtered export.

No raw save files, hidden-state dumps, credentials, or game assets in committed docs or fixtures. Unsupported formats should be rejected.
