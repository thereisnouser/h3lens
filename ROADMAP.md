# Roadmap

Target: a local, read-only JSON exporter for player-accessible state in unprotected HotA 1.8.1 single-player scenario saves.

## Current status

The research decoder and draft JSON contract work independently. Public export is blocked: the HotA checksum contract, ownership and visibility have not been established.

- [x] Bounded container inspection and binary reader.
- [x] Candidate player resources, hero roster, names, numeric attributes and armies.
- [x] Candidate town roster, record locator, names and garrisons ([PR #30](https://github.com/thereisnouser/h3lens/pull/30)).
- [x] Draft own-state schema, serializer and synthetic validation, including exact integer types.
- [x] Aggregate corpus, checksum and UI comparison tools.

Validation baseline (2027-01-02): 294 synthetic tests passed on the cleanup revision; the user-reported corpus contained 31/31 successful candidate snapshots, 31 unchanged inputs and 0 CRC matches. Two reported UI comparisons yielded 72 matches, 0 mismatches and 4 skips. The exact corpus revision and file manifest were not recorded, so these results are not comprehensive or independently reproducible. See [verification](docs/VERIFICATION.md).

## 1. Own-player state

- [x] Integrate town composition into the candidate snapshot using one selected player slot ([PR #34](https://github.com/thereisnouser/h3lens/pull/34)).
- [x] Recognize additional town signature variants ([PR #35](https://github.com/thereisnouser/h3lens/pull/35)); standalone predicate regression reproduced on 36 saves (32/36 baseline, 36/36 revised, unchanged SHA-256). Full package corpus regression remains pending.
- [x] Add isolated candidate recruitment decoder ([PR #36](https://github.com/thereisnouser/h3lens/pull/36)). Standalone predicate check on 44 local saves resolved 56 selected-slot town references: 51 first-group, five second-group, no ambiguous or all-zero groups; all input hashes unchanged. Not a package run or independent UI verification.
- [ ] **Next:** integrate candidate recruitment into town composition with isolation and rejection tests; verify full package corpus.
- [ ] Establish cross-faction recruitment semantics and building masks; extend UI comparisons to towns.
- [ ] Complete own-state fields required for the first release, with independent ownership and creature mapping checks (including sparse player slots and turn selection).
- [ ] Resolve the container checksum contract. This is a release blocker; do not repeat disproven hypotheses without new evidence.

## 2. Accessible map and objects

- [ ] Verify map dimensions, coordinate system, exploration/visibility mask boundaries, orientation and player/layer bits.
- [ ] Locate terrain and objects and establish which attributes are actually visible to the player, including other heroes and towns when the UI reveals them.
- [ ] Test that changes outside the player's accessible state cannot alter the export, including metadata.

## 3. First release

- [ ] Extend the draft JSON contract to verified own towns and accessible map/object data.
- [ ] Implement verified snapshot construction and a local export CLI; validate schema and semantic invariants.
- [ ] Run end-to-end regression on authorized target-version saves and controlled UI observations; include Windows installation and execution.
- [ ] Document supported fields, limitations and errors, then tag the first release.

Integrity, ownership and visibility are mandatory release gates. Development can proceed on synthetic tests and research candidates while real-save evidence is missing; candidate success is not a release criterion.

Later: other versions, campaign and multiplayer support subject to separate verification, and an optional interface. No save editing or game automation.
