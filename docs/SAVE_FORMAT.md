# Save format research

Status: M1 experiment 01 complete. Candidate layout observed in one reference save with an invalid gzip CRC; not yet validated against fresh controlled saves or UI ground truth.

Target: unprotected HotA 1.8.1 single-player scenario saves, initially the classic All for One map. Support is not yet demonstrated by H3Lens.

## Sources
- https://github.com/suurjaak/h3sed (MIT; LICENSE.md, CHANGELOG.md, src/h3sed/version/hota.py reviewed during project selection)
- https://github.com/mkalinowski2/h3save-parser (unlicensed; README and metadata reviewed for candidate assessment only; no code reuse)

The prior prototype was recovered and audited. It is a wrapper that patches the unlicensed parser at runtime; its code is not a reusable independent parser. The prior JSON was used only as a comparison reference.

## Experiment 01 — reference save (2026-12-31)

Method: install h3sed 4.3 in an isolated research directory; use Savefile read API only, compare selected Red-owned values with prior filtered snapshot; compare original file hash before/after. No raw save or game data was committed.

| Observation | Evidence | Confidence |
|---|---|---|
| Outer gzip signature | First three bytes 1F 8B 08 | Observed in reference only |
| Standard gzip/zlib validation | Both reject CRC; trailer ISIZE agrees with decompressed length and stored CRC is nonzero but differs from calculated CRC | Observed; cause unknown |
| h3sed reading behavior | `metadata.patch_gzip_for_partial()` suppresses trailer validation; library successfully reads reference | Verified source and experiment; not a production guarantee |
| Inner scenario identifier | ASCII `H3SVG` at decompressed offset 0 | Observed through h3sed |
| Game version bytes | Offset 8 = 44; offset 12 = 11; h3sed classifies HotA | Observed; exact marketing-version mapping remains to be established |
| Candidate faction record length | 149 bytes; h3sed HotA configuration | Observed in parsed own-player record |
| Candidate resource layout | Record-relative offset 96, seven little-endian unsigned 32-bit values, ordered wood, mercury, ore, sulfur, crystal, gems, gold | Independent struct read of own-player record matched seven prior snapshot values; locator not independently verified |
| Own-player data agreement | Map name, resources, hero/town names and counts, hero coordinates, primary stats, level, experience, mana and army composition, town coordinates | Cross-parser agreement on one sample, not UI validation |
| Save unchanged | SHA-256 before/after read identical | Verified |

Reference code: h3sed 4.3, `metadata.py` (container, version and regex-based entity discovery), `version/hota.py` (version-specific ranges), `faction/resources.py` (resource decoding). h3sed discovers records with regexes, not a comprehensive structural map parser. No code copied into H3Lens. Its integer model may clamp decoded values; do not adopt editor mutation/normalization semantics without review.

## Integrity and visibility gates

- Reject malformed, protected and unknown containers by default; do not infer that a reference CRC mismatch is normal for all HotA saves. Establish cause or a narrowly justified validation contract from fresh samples before supporting any CRC-invalid input. No production bypass implemented.
- Version bytes are observations, not a sufficient signature for compatibility. Check multiple controlled samples and structural invariants.
- Do not infer current player from the first faction or a hard-coded color. No date, current-player locator, fog mask, buildings or complete map format has been verified.
- Comparing two readers is not ground truth; the next validation uses the game UI and controlled changes. Record only relevant structural findings, never hidden object values.

## Research record template

For each field: format/version, relative or absolute offset, length/type, interpretation, evidence from controlled samples, visibility semantics, confidence, tests and provenance.

## Experiments
- Save before/after one known UI action that changes a single resource, hero, town or movement field; compare decompressed structure only once container handling is verified.
- Compare selected player perspective and UI-known values in controlled samples.
- Save before/after exploring a small region; compare candidate mask changes with exact in-game observations. Do not assume revealed tiles expose every attribute or current state.
- Establish negative controls with unrelated hidden-state changes; check no change in filtered export.

No raw save files, hidden-state dumps, credentials, or game assets in committed docs or fixtures. Unsupported formats should be rejected.
