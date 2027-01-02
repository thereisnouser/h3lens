# HotA save format notes

Target: unprotected HotA 1.8.1 scenario saves. All layouts below are experimental; they are not a complete format specification. The [verification requirements](VERIFICATION.md) apply even when candidate decoding succeeds.

Offsets are relative to the decoded data or to the stated record anchor. Multi-byte integers are little-endian.

## Container

| Location | Observed layout |
| --- | --- |
| Outer header | `1f 8b 08 00 00 00 00 00 00 0b` |
| After the 10-byte header | Raw DEFLATE stream |
| Last 8 bytes | Two uint32 values: stored checksum and decoded size (ISIZE) |
| Decoded offset 0 | ASCII `H3SVG` |
| Decoded offsets 8 and 12 | Version-marker bytes 44 and 11 |

The strict reader uses standard gzip validation. The separate research reader checks the fixed header, input/output bounds, stream termination, trailer length, ISIZE and inner signature, but reports CRC status instead of claiming integrity.

The latest user-reported corpus run yielded 31 research containers and zero standard CRC matches. Controlled same-state resaves can have different decoded bytes but identical stored checksums. The checksum algorithm and coverage are unresolved; neither DEFLATE termination nor ISIZE alone proves integrity.

The five-file controlled checksum series rejected standard CRC32 of decoded bytes, CRC32 of the compressed payload, Adler32 of decoded bytes, inverted CRC32 and seeded CRC32. Filename normalization (zeroing or omitting the differing filename byte or stem) and standard CRC32 of every nonempty decoded prefix also failed. Treat these as negative evidence on the tested series, not an exhaustive search. Do not repeat the same hypotheses without new evidence.

See `parser/container.py`, `parser/research_container.py` and `tools/audit_checksums.py`.

## Player records

The candidate locator searches for eleven zero bytes followed by 01 or 02 and eight consecutive 149-byte slots. All slots must satisfy the town-list structure below; missing or multiple matches are rejected.

| Slot offset | Candidate field |
| --- | --- |
| 0 | Selected hero ID, FF if absent |
| 1–8 | Hero roster IDs, FF for empty entries |
| 12 | Human-slot marker (03) |
| 22 | Town count |
| 24–95 | Town IDs followed by FF padding |
| 96–123 | Seven uint32 resources: wood, mercury, ore, sulfur, crystal, gems, gold |

The active turn has a separate empirical signature: eight zero bytes, a color index (0–7), then `00 00 00 01 00 00 00 ff`. The human-slot marker alone cannot distinguish the active player in Hot Seat. Consistent indices and roster references are not independent proof of ownership.

Resource exchanges, hero recruitment/selection and town captures inform these hypotheses. Supported slot count, record boundaries and generality beyond controlled cases remain open.

See `parser/active_player.py`, `parser/player_array.py`, `parser/player_state.py` and `parser/hero_roster.py`.

## Hero records

Candidate lookup is restricted to IDs in the selected slot's roster, not every hero-like signature. The 30-byte locator has a fixed nine-byte prefix `ff 00 00 00 ff ff ff 00 ff`, the requested ID at +9, FF FF at +12 and four zero bytes at +26. Other bytes in this signature are not interpreted.

The candidate name starts 168 bytes after the signature.

| Name-relative offset | Candidate field |
| --- | --- |
| −138 | Maximum movement (uint32) |
| −134 | Current movement (uint32) |
| −130 | Experience (uint32) |
| −122 | Mana (uint16) |
| −56 | Seven creature IDs (uint32) |
| −28 | Seven army counts (uint32) |
| 0 | ASCII name in a 13-byte NUL-padded window |
| +69 | Attack, defense, spell power and knowledge (four uint8 values) |

An empty army slot is represented by creature ID FFFFFFFF and count 0. Occupied slots require nonzero counts. Preserve position and repeated creature types.

Controlled movement, recruitment and hero-selection samples provide partial evidence. The two user-reported UI comparisons matched 72 of 76 checks; the other four were skipped. The proposed displayed-level field was contradicted by a recruitment sample and is not decoded. Name encoding, coordinates, skills, artifacts and full record boundaries remain unresolved.

See `parser/hero_locator.py`, `parser/hero_decoder.py` and `parser/hero_name.py`. Creature reference mappings retain [h3sed attribution](H3SED_LICENSE.md).

## Town records

The experimental town locator searches for either eight zero bytes or `01 10 00 00 00 00 00 04`, followed by the requested town ID and player index. The marker at record +16 accepts `ff ff` or `1b 1e`; its meaning is unknown. It checks candidate name bounds, ASCII encoding, prefix markers and garrison sentinel/count consistency, rejecting ambiguity.

| Offset relative to town name | Candidate field |
| --- | --- |
| −72 | Town ID |
| −71 | Owner index |
| −70 | Construction flag (interpretation provisional) |
| −62 | Seven creature IDs (uint32) |
| −34 | Seven garrison counts (uint32) |
| −2 | Name length (uint16) |
| 0 | Name (ASCII, 1–64 bytes in current locator) |

Recruitment experiments suggest two uint16 pool counts immediately after the name. Construction changes at name+97 and name+105 (both 128 to 129 in one historical Blacksmith comparison) suggest building flags, but their encoding, faction mapping and extent are not established. These fields are not part of the current decoder. A repeated local check of `town-01/02/03.GM1` found name offset 171933 in all three, the first two little-endian uint16 values after the name changing from 14/8 to 11/4 after recruitment, and the remaining twelve uint16 values in that 28-byte window all zero. The bytes at name+97 and +105 changed from 0x80 to 0x81 after construction. Input hashes were unchanged. This does not establish the full pool layout or building mapping.

A separate read-only check of six controlled town saves (11 matching records, including the neutral capture control) reproduced the 14-value uint16 window at the end of names of lengths 6, 7 and 8. Candidate eight-byte building windows start at name end +91 and +99; their first bytes change from 0x80 to 0x81 in the Blacksmith trial. Both windows retain their first bytes after recruitment. All six input SHA-256 hashes were unchanged. The capture control differs in the first window at byte +6 (0x80 versus 0xa0 in the other towns), so the two windows must not be treated as identical masks. Only the first two recruitment values have controlled UI evidence; further tiers and factions require new observations.

Controlled seven-tier recruitment pair (`town-recruit-before/after.GM1`, user UI screenshots, day 1): both decoded lengths 315215, Forest name offset 54551, ID 2, owner 0. The 14 uint16 values at name end are seven zeros followed by [14,8,7,5,3,2,1] before and seven zeros followed by [13,7,6,4,2,1,0] after. Garrison IDs change from seven empty sentinels to [15,17,19,21,23,25,27], each count 1. Resources match the UI at offset 52229. Construction flag and both candidate building windows remain unchanged. Both input hashes unchanged; raw DEFLATE EOF and ISIZE checked. Stored checksum 2725132219 is shared despite distinct decoded CRC32 values. This supports a base/upgraded seven-tier grouping hypothesis, not independent pool semantics. Test mixed dwelling upgrades before implementing recruitment fields.

Historical trial cases (reproduce before marking these layouts verified):

| Trial | Expected observation or candidate value |
| --- | --- |
| `town-01/02/03.GM1` | One town, candidate ID 1. Build Blacksmith, then recruit 3 and 4 units from the first two pools (14/8 to 11/4); candidate garrison IDs 16/14 with counts 4/3. |
| `town-two.GM1` | Two towns, candidate IDs 2 and 3. |
| `town-capture-before/after.GM1` | Candidate roster [2,3] to [2,3,4]; captured town ID stays 4, owner FF to 0. The byte at name−5 changes, so it is not a stable ID. |

These are historical hypotheses from controlled samples, not a substitute for independently repeated observations. The town locator is synthetic-tested; real-save linkage, full boundaries and generalized ownership still require confirmation.

See `parser/town_locator.py`.

## Exploration and visibility

A candidate map region has two bytes per tile and a size-dependent row stride. Movement comparisons on Small, Medium and Large maps suggest changes in a player-specific first-byte bit plane. No-action resaves provide a useful negative control.

Experimental locator: width byte at decoded offset 90, marker `01 bf 0c 40` with proposed region start 12 bytes after the marker, length `2 × width²` for one surface layer and observed following bytes `19 00 00 00 0c 00 00 00`. Red bit 0 and Blue bit 1 are movement-based hypotheses, not verified visibility semantics. Exact boundaries, orientation, second-byte semantics and underground handling are not established.

Persistent exploration is not the same as current visibility; neither proves which object attributes a player can inspect. No map or enemy-state export is implemented.

## References and evidence

- [h3sed](https://github.com/suurjaak/h3sed): container and record research reference, MIT-licensed creature data. Its reader suppresses standard gzip checksum validation; H3Lens does not treat that behavior as an integrity contract.
- [Detailed research notes before consolidation](https://github.com/thereisnouser/h3lens/blob/e4f0292f102439350ada6900405867f08b8d9406/docs/SAVE_FORMAT.md): individual experiments, signatures and observations.
- [Historical development log and corrections](https://github.com/thereisnouser/h3lens/blob/e4f0292f102439350ada6900405867f08b8d9406/PROGRESS.md): provenance and limitations of earlier measurements. Some purported local runs lack supporting execution records; do not rely on those claims without reproduction.
- [Current validation status](../ROADMAP.md).

Report new findings with format/version, offset and type, controlled action, observation source, input hash check and uncertainty. Keep actual saves and raw data private.

Mixed dwelling trial (`town-mixed-before/after/base.GM1`): decoded length 315276, Forest name offset 54612, town ID 2, owner 0. The first seven uint16 values after the name are zero in all three; the next seven are [14,8,7,5,3,2,1], [13,7,6,4,2,1,0], and [13,6,6,4,2,1,0]. Garrison IDs after first recruitment are [14,17,18,21,22,25,26], each count 1; after base recruitment ID 17 is replaced by 16. Both candidate building windows are unchanged. Raw DEFLATE EOF, eight-byte trailer, matching ISIZE and unchanged input hashes checked. Mixed upgrades disprove the base/upgraded grouping hypothesis; the second group tracks shared tier availability in this trial. The first group's semantics remain unknown. Do not generalize until the earlier first-group observations are reconciled.

Recheck of all 11 town trial files: Forest and Oakwood name-length anchors reproduce both recruitment groups within the same save. The byte at name start -69 is 0x00 in town-01 and 0x18 in both seven-tier and mixed Forest controls. The two latter controls also have identical candidate building windows (e93ea00d0000bfff / efffff0f0000bffb), despite different dwelling upgrades shown in their recruited armies. Thus these windows cannot yet be used as a definitive built-dwelling mapping. All 11 files reached raw DEFLATE EOF with eight trailer bytes and unchanged SHA-256. Next: test whether the two seven-value groups represent a shared tier count split by another property; do not assume a selector or sum without a discriminating trial.

Controlled dwelling construction trial (`town-build-before/after/recruit.GM1`): decoded length 314643 each, Forest name offset 54554, candidate ID 2 and owner 0. First seven uint16 values at name end change [14,8,0,0,0,0,0] -> [14,8,7,0,0,0,0] -> [14,8,6,0,0,0,0]; second seven remain zero. Byte at name start -70 changes 0 -> 1 -> 1. Both candidate building windows at name end +91 and +99 set bit 16 on construction and retain it after recruitment. Garrison first slot changes from empty to creature ID 18, count 1, matching final UI. Raw DEFLATE EOF, eight-byte trailer, ISIZE and unchanged input hashes checked for all three. Only final UI screenshot supplied. This trial establishes that constructing the third dwelling does not switch recruitment groups; group selection remains unresolved.

Recruitment regression: a standalone read-only check of 14 town trial files verified DEFLATE EOF, eight-byte trailers, ISIZE and unchanged SHA-256. For 26 unique named red-owned records (Forest, Oakwood, TestTown; name length checked, candidate owner byte zero), 21 have only the first seven-value group nonzero and five only the second; none have both or neither nonzero. A conservative candidate decoder could select the sole nonzero group and reject both nonzero; all-zero handling and cross-faction semantics remain unverified. This is a named-record check, not a full package regression.

Controlled Centaur dwelling upgrade (`town-upgrade-before/after/recruit.GM1`): actual read-only comparison of three files, decoded length 314683, unique Forest name at 54594 with candidate ID 2 and owner 0. DEFLATE EOF, eight-byte trailer, ISIZE and unchanged SHA-256 verified. Recruitment groups change from (14,8,0,0,0,0,0)/(0,0,0,0,0,0,0) to (0,8,0,0,0,0,0)/(14,0,0,0,0,0,0), then second-group tier 1 decreases to 13. Final garrison ID 15 count 1 matches UI. This disproves the whole-group exclusivity assumption in the current decoder: select per tier rather than per group, subject to validation of overlapping nonzero tier values. Construction flag changes 0 to 1 and remains 1. First candidate mask changes 80c000000000a004 to 808020000000a004 (clear bit 14, set bit 21); second changes 80c000000000bffb to 80c020000000bffb (set bit 21 only). Neither changes during recruitment. UI supplied for post-upgrade and post-recruit states only. Full mask semantics remain unresolved.

Controlled construction chain (`town-chain-00` through `06.GM1`, HotA 1.8.1, Forest, user screenshots): day 1 baseline, Tavern, day 2 Town Hall, day 3 Marketplace, day 4 Mage Guild 1, day 5 Blacksmith, day 6 City Hall. A read-only binary comparison of all seven files checked raw DEFLATE EOF, eight-byte trailers, ISIZE and unchanged SHA-256; zero standard CRC matches. Unique red-owned length-prefixed Forest name anchors were found in each file. The little-endian uint64 windows at name end +91 and +99 gained the following zero-based bits respectively: Tavern 53 / none; Town Hall 11,59 / 11; Marketplace 62 / none; Mage Guild 1 48 / none; Blacksmith 0 / 0; City Hall 12,60 / 12. No bits cleared in either window. Construction byte at name start -70 was 0 initially and 1 in every post-build save. No pre-build next-day control was supplied, so daily reset is not independently established. The second window alone cannot represent all built structures; the first is a candidate mapping, not a verified general building catalog. Town Hall and City Hall each set two bits; lower hall bits persist. UI income was 500,500,1000,1000,1000,1000,2000. No public export authorized.
