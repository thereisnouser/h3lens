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
- [x] Recognize additional town signature variants ([PR #35](https://github.com/thereisnouser/h3lens/pull/35)); standalone predicate regression reproduced on 36 saves (32/36 baseline, 36/36 revised, unchanged SHA-256). Subsequent package regression passed on the user's 39-save corpus (PR #37).
- [x] Add isolated candidate recruitment decoder ([PR #36](https://github.com/thereisnouser/h3lens/pull/36)). Standalone predicate check on 44 local saves resolved 56 selected-slot town references: 51 first-group, five second-group, no ambiguous or all-zero groups; all input hashes unchanged. Not a package run or independent UI verification.
- [x] Integrate candidate recruitment into town composition ([PR #37](https://github.com/thereisnouser/h3lens/pull/37)); CI passed on Windows/Linux with Python 3.12/3.13. User-reported full package regression at `b849762871cdbb3aff4c57224486d11413288ff7`: 39 containers, 39 snapshots, 39 unchanged inputs, 0 I/O errors, 0 CRC matches. A subsequent user-run regression on merged main (`6a2c9bd4113620e17dc32e8925a59d37beb4f159`) passed with 47 containers, 47 snapshots, 47 unchanged inputs, 0 I/O errors and 0 CRC matches. Corpus manifest not recorded; these runs establish structural compatibility, not field accuracy.
- [x] Resolve recruitment per tier ([PR #38](https://github.com/thereisnouser/h3lens/pull/38)); disjoint nonzero groups accepted, overlapping tiers rejected. CI passed on Windows/Linux, Python 3.12/3.13. User-run package regression at `41c5586e250f71e5e1071d186380603ef8ae2c14`: 50 containers, 50 snapshots, 50 unchanged inputs, 0 I/O errors, 0 CRC matches. File manifest and independent field comparisons remain pending.
- [x] Decode six observed Rampart building bits and compose them into candidate towns ([PR #39](https://github.com/thereisnouser/h3lens/pull/39)); CI passed on Windows/Linux, Python 3.12/3.13. User-run package regression at `4d82c47d5ab3f8108b1e4f3d8ff297917a788858`: 57 containers, 57 snapshots, 57 unchanged inputs, 0 I/O errors, 0 CRC matches. This is structural compatibility, not a complete building catalog or independent field validation.
- [x] Extend UI comparisons to towns ([PR #40](https://github.com/thereisnouser/h3lens/pull/40)); CI passed with 369 tests. User-reported town-chain-00 through 06 comparisons: 112 matches, 0 mismatches, 112 skips across seven saves. The requested revision was `bf9ad053d4ecbefc85557cf530d58eb669bb76a3`; actual local HEAD and file hashes were not supplied. The second town name was inferred from an earlier trial, not independently observed in these screenshots. Results support the six Rampart building mappings, not general ownership or cross-faction accuracy.
- [x] Run recruitment and garrison UI comparisons. User-run initial comparison at `616887e3d280c913b3781fea53f1533b3491c9ba`: 55 matches, 11 mismatches, 126 skips across six saves. Four saves matched all supplied observations. Two mixed-town comparisons were repeated after reassigning observations using binary-state information: 22 matches, 0 mismatches, 42 skips (repeat HEAD not supplied). These repeats are not independent ground truth; the original mismatches remain part of the record. No decoder changes.
- [ ] **Next:** independently verify mixed garrisons with explicitly paired UI screenshots and saves; establish complete building mask and cross-faction recruitment semantics.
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
