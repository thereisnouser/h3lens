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
- [ ] **Next:** investigate town locator failures before extending town fields. An independent reproduction of the locator predicates at revision `6615715` on 36 local saves resolved all selected-slot town references in 32 saves, including all six controlled town samples. Four failed: `green-resources.GM1`, `hotseat-red.GM2`, `small-after.GM1`, `small-before.GM1`. All input SHA-256 hashes were unchanged. This was a standalone predicate check, not execution of the installed package; full corpus regression remains pending.
- [ ] Establish recruitment pools and building mask semantics using controlled construction and recruitment; extend UI comparisons to towns.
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
