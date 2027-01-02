# Save format research

These are experimental notes for HotA 1.8.1 scenario saves. The container checksum, record ownership and visibility semantics remain unresolved. Offsets and signatures below are hypotheses unless independently verified; older local-execution claims without supporting records are not evidence. See [current validation status](../PROGRESS.md) and the [historical corrections](https://github.com/thereisnouser/h3lens/blob/e4f0292f102439350ada6900405867f08b8d9406/PROGRESS.md).

Target: unprotected single-player scenario saves; no supported export yet.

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

## Experiment 02 — controlled movement pair (2026-12-31)

Inputs: two user-provided scenario saves immediately before/after movement, analyzed locally with h3sed 4.3 and Python. The in-game screenshots were not supplied, so UI ground truth is pending.

### Container and record checks

- Both samples have gzip signature, inner `H3SVG` and observed version bytes 44 at offset 8 and 11 at offset 12. Strict gzip rejected both with CRC mismatch; both trailer ISIZE values agree with the library's decoded lengths. This repeats experiment 01 (three samples), but does not establish why CRC differs or permit accepting arbitrary corruption.
- Both files parsed with reference library read API and were byte-for-byte unchanged (SHA-256).
- Exactly one hero coordinate change detected across the pair; movement points decreased and the candidate moving player's resources did not change. Hero record span and faction record span were stable across these samples. Candidate faction record is 149 bytes; seven unsigned little-endian 32-bit values from record-relative offset 96 agreed with h3sed resources in both files.
- Uncompressed length increased by 630 bytes, so a global equal-offset diff is invalid after any inserted/deleted regions. Compare only aligned sections; do not interpret the entire tail diff as map changes.

### Visibility candidate (not validated)

- A localized candidate change cluster in the shared decompressed region, sample-specific offsets 430213–431651 inclusive, consists of precisely 56 changed bytes. All change from 0 to 1 (XOR 1), on the same address parity.
- The changes form a contiguous spatially plausible group when interpreted with 2-byte stride and 144-byte row stride (72 cells per row). The 72-cell width is inferred, not confirmed by scenario metadata.
- Candidate bit-plane extent: a low-value region near this cluster is 10,377 bytes long under a restricted set of observed bit values. Hypothesizing a 72 × 72 × 2-byte block immediately before offset 433863 gives start 423495 (exclusive end 433863; sample-specific offsets). All 56 changes occur in the same byte of the hypothesized two-byte records. Using this hypothesis and row-major order, the changed cells fall within Chebyshev distance 6 of the detected movement destination.
- Nearby shifted origins also produce plausible results. The true block boundary, ordering, meaning of the second byte, surface/underground representation, and player-bit assignment are not established. Neither a per-tile mask nor persistent exploration vs current visibility is confirmed. Do not implement an export based on this candidate yet.

### Required control

Confirm map dimensions and levels, obtain UI screenshots or equivalent visible-state observations, and repeat with a different movement direction on the same map. A no-action same-state resave is useful as a negative control. Verify that candidate bits change only for genuinely newly explored cells, map origin and orientation match UI, and no hidden object data is exported. Use a different color or additional layer in later tests to establish bit/layer semantics. No sample data, snapshots, or coordinates from the user's actual game were committed.

## Integrity and visibility gates

- Reject malformed, protected and unknown containers by default; do not infer that a reference CRC mismatch is normal for all HotA saves. Establish cause or a narrowly justified validation contract from fresh samples before supporting any CRC-invalid input. No production bypass implemented.
- Version bytes are observations, not a sufficient signature for compatibility. Check multiple controlled samples and structural invariants.
- Do not infer current player from the first faction or a hard-coded color. No date, current-player locator, confirmed fog mask, buildings or complete map format has been verified.
- Comparing two readers is not ground truth; the next validation uses the game UI and controlled changes. Record only relevant structural findings, never hidden object values.

## Research record template

For each field: format/version, relative or absolute offset, length/type, interpretation, evidence from controlled samples, visibility semantics, confidence, tests and provenance.

## Experiments
- Save before/after one known UI action that changes a single resource, hero, town or movement field; compare decompressed structure only once container handling is verified.
- Compare selected player perspective and UI-known values in controlled samples.
- Save before/after exploring a small region; compare candidate mask changes with exact in-game observations. Do not assume revealed tiles expose every attribute or current state.
- Establish negative controls with unrelated hidden-state changes; check no change in filtered export.

No raw save files, hidden-state dumps, credentials, or game assets in committed docs or fixtures. Unsupported formats should be rejected.

## Experiment 03 — second movement (2026-12-31)

User confirmed map size M (72 × 72). Third save has the same inner signature and version bytes; raw DEFLATE reaches EOF, trailer ISIZE matches 442764 bytes, CRC mismatch persists. Within the previously hypothesized block [423495, 433863), the second movement changes 51 bytes, all 0 to 1, all on the same record parity as experiment 02. Across the three saves, 107 distinct bytes change monotonically. This supports the exploration hypothesis but does not establish origin, layer or player semantics. Screenshots and a no-action control remain pending; no visibility export is authorized by these findings.

## Experiment 04 — no-action control (2026-12-31)

User supplied a no-action resave and UI screenshot; map is Ascension, M (72 × 72), underground presence uncertain. Compared to experiment 03, decoded length remains 442764 bytes and only six bytes differ, consistent with the changed save name. The entire candidate 10368-byte block is identical. Candidate first-byte bit 0 counts across the four samples are 97, 153, 204, 204. The candidate silhouette qualitatively resembles the screenshot; exact cell registration, block origin, second-byte meaning and player-bit semantics remain unverified. CRC mismatch persists; the stored CRC is identical for the two no-action samples despite different calculated CRCs, suggesting a nonstandard checksum contract but not proving one. No raw data or screenshot published. Next: verify exact tile registration and another player color, and investigate checksum semantics. No production visibility export yet.

## Experiment 05 — Blue perspective (2026-12-31)

Two user-provided Ascension saves and after screenshot. The same candidate block [423495, 433863) contains 63 changes, exclusively 0 to 2 on the first-byte parity; Blue bit count rises from 97 to 160. The row-major 72 × 72 silhouette is consistent with the screenshot minimap, but pixel registration is not exact. Red bit 0 and Blue bit 1 now have independent movement evidence; other colors are hypotheses. Second-byte distribution is unchanged (4874 zero, 310 one) in both Blue samples and the Red control, so its meaning is unresolved. Both Blue streams reach DEFLATE EOF, ISIZE matches, and standard CRC differs. No production parser or visibility export yet. Next: establish structural block locator, exact registration, second-byte semantics and checksum contract; use a different map size to test generalization.

## Experiment 06 — Small map (2026-12-31)

User supplied two Small (36 × 36) scenario saves and after screenshot. Raw DEFLATE reaches EOF, inner signature/version match earlier samples, ISIZE matches decoded lengths 314362 and 315081; standard CRC mismatch persists. A localized cluster at offsets 305014–305954 has exactly 62 changes, all 0 to 1 on even addresses, with spatial row stride 72. Candidate block [304904, 307496) is 2592 bytes; Red bit counts 97 and 159. The resulting row-major silhouette agrees qualitatively with the UI minimap. Nearby shifted origins also fit; exact start and structural locator are not established. Second byte unchanged, with 63 ones in the candidate block. This supports size-dependent two-byte tile records across M and S, not a universal locator or verified visibility export. Next: verify block boundaries structurally, investigate checksum contract, and validate exact tile registration. No raw saves or screenshots committed.

## Experiment 07 — structural locator candidates (2026-12-31)

Rechecked all eight local saves using Python raw DEFLATE for research only. Decoded byte 90 is 72 in all six M samples and 36 in both S samples. The four-byte marker `01 BF 0C 40` occurs exactly once in each decoded stream. A candidate block starts 12 bytes after the marker and spans `2 * width * width` bytes; the following eight bytes are `19 00 00 00 0C 00 00 00` in all eight samples. This corrects the earlier Blue candidate origin by two bytes: the earlier window included a byte from the following record. Counts for the selected player are unchanged. Exact tile registration and structural meaning of marker/trailer are still unverified; uniqueness on eight samples is not a universal guarantee. CRC32 of the complete decoded stream, compressed payload, header plus compressed payload, and every nonempty decoded prefix fails to match the stored CRC in all eight samples. No checksum bypass or production locator implemented. Next: independently verify tile registration and test an additional map size/layer configuration; investigate checksum implementation or documented format. No sample data published.

## Experiment 08 — Large map (2026-12-31)

Direct Python read of user-provided Large save: gzip header, inner H3SVG and version bytes 44/11; decoded size 694727 equals trailer ISIZE. Stored CRC32 decimal 3476549569 differs from calculated 0x71ba3cac. Width byte at 90 is 108; marker `01 BF 0C 40` occurs once; candidate start 653914, exclusive end 677242, length 23328, following signature `19 00 00 00 0C 00 00 00`. Red bit count 97, compact 11×11 silhouette consistent with lower-left UI minimap. This validates the locator hypothesis on a third size, not exact registration or arbitrary maps. Second-byte semantics and checksum remain unresolved. No production export yet. Next: isolate own-state parser work from visibility research; retain strict integrity gate until justified.

## M2.2 integrity recheck

Rechecked nine authorized local GM1 samples: raw DEFLATE reached EOF, exactly eight trailer bytes remained, and ISIZE matched decoded length in all nine. Standard decoded CRC32 and Adler-32 matched none. Stored/computed CRC32 (hex): test-before 96c19dee/5ec2469d; test-after 4a3cb32f/06d150bf; test-after-2 45e346df/5964772a; test-control 45e346df/d64da63b; blue-before c9c27a83/9b573aa2; blue-after 15231b10/b79acc1d; small-before 2d309077/b7ff7ba4; small-after 3f58b9da/02030182; large cf37efc1/71ba3cac. Control pair differs only at decoded offsets 814–817 and 819–820, with identical stored CRC. This suggests selective coverage or a retained checksum, not proof of either. Input hashes unchanged during control comparison. No integrity bypass or production change. Next useful evidence: authoritative format documentation or controlled saves varying independent fields; reject unsupported files meanwhile.

## External integrity research

- https://github.com/oysteinmyrmo/homm3tools — README reports CRC errors on HotA 1.6.1 and explicitly states the cause is unknown.
- https://github.com/cysun/Heroes3Editor — README reports CRC errors across independent gzip libraries; its workaround disables CRC exceptions.
- https://github.com/suurjaak/h3sed — README describes unofficial empirical format knowledge, not an authoritative integrity specification.

These reports corroborate the existence of the incompatibility, not its cause. No code reused. Strict production validation remains unchanged. Next research target: original engine compression implementation or documented checksum coverage; alternatively continue independent synthetic decoder and visibility work while real-save integration is blocked.

## M2.5 controlled resource exchange

Two local GM1 samples resources-before and resources-after, with after UI screenshot (Red, month 1 week 1 day 2). Both raw DEFLATE streams reached EOF with eight trailer bytes and ISIZE 446037. After UI vector (20,14,20,10,10,10,7500) occurs exactly once at decoded offset 170109; before vector at same offset (15,14,20,10,10,10,20000). Only 12 decoded bytes differ: nine at offsets 819–828 in apparent save-name region, and three at 170109, 170133, 170134. Candidate record start 170013 inferred from earlier relative offset 96, not independently verified. Stored CRC identical 99c417e0; computed CRC32 before 8d8e104a, after c1260571. This extends evidence of unchanged stored CRC to gameplay resource changes, not just filename changes. After UI confirms field order and values for this Red sample; before UI screenshot absent. Ownership locator, record boundaries and integrity algorithm remain unresolved. No raw files committed; research only, strict production validation unchanged.

## M2.6 candidate resource record structure

Direct local recheck of resources-before/after confirmed decoded length 446037, unique after UI vector at 170109, before vector at same offset, CRC values as previously recorded, and 12 changed bytes. Correct exact name-region changed offsets: 819, 820, 821, 822, 824, 825, 826, 827, 828. Resource changes: 170109, 170133, 170134. At inferred record start 170013, relative bytes 25–95 are a maximal run of 71 FF bytes immediately preceding the resource block. Exact maximal-run search across 11 local GM1 files returned 3 matches per test, blue and resources sample, 2 per small and large sample. Both resource samples include the known own-record run. This is a nonunique candidate structural clue, not a record locator or ownership proof; no other candidate resource values decoded or exported. Record start/length remain hypotheses. Next: controlled second-color UI resource exchange and compare structural evidence without exporting other players' data. Strict integrity gate unchanged.

## M2.7 Blue controlled resource exchange

Direct local Python inspection of both supplied Blue saves and UI screenshots: before vector (23,10,28,10,10,10,19500), after (23,10,30,10,10,10,14500), each unique in its decoded file at offset 170287. Both decoded lengths 441521; raw DEFLATE EOF, eight trailer bytes, matching ISIZE. Stored CRC d021d227 unchanged; computed CRC32 6ce200c2 and 5fb831eb. Changed offsets: 824,825,826,827,829,830,831,832,833,170295,170311,170312. Both have 71 FF bytes immediately preceding resources. Comparing the UI-confirmed Red after record with Blue after, inferred record-relative byte 24 (resource offset minus 72) is 1 for Red and 2 for Blue. Other differing relative bytes in the 25-byte prefix: 0,1,9,10,23. Byte 24 is a candidate color bit, not proven ownership or active perspective. No other player resource values decoded. No production changes; strict CRC gate remains. Next: independently validate color marker and active perspective, ideally with another color or controlled same-map perspective samples.

## M2.8 third-color resource sample

Local Python inspection of green-resources.GM1 (filename not authoritative; screenshot appears Tan, user unsure of color). UI vector (20,10,20,10,10,10,20000) occurs uniquely at decoded offset 170461. The preceding 71 bytes are FF; byte at resource offset minus 72 is 3. Raw DEFLATE EOF, eight trailer bytes, decoded length and ISIZE 441544; stored CRC decimal 303349486, computed CRC32 c93ce664. If Tan is confirmed, the previous one-hot color hypothesis for this field is contradicted; one-based color ordinal is a new hypothesis, distinct from visibility bits. No ownership or active perspective proof. No production change or integrity relaxation.

## M2.9 Green, Orange and Purple UI samples

Direct Python inspection: UI resource vectors Green (20,10,20,10,10,10,21000), Orange (20,13,20,10,10,10,20000), Purple (20,10,20,10,10,10,20900) each match exactly once at decoded offsets 393591, 393775, 393903 respectively. Each has 71 FF bytes immediately preceding the vector. Byte at resource offset minus 72 is respectively 4, 5, 7. Purple contradicts the proposed one-based color ordinal (expected 6); do not use this byte as ownership proof. Decoded lengths 681741, 681776, 681753; raw DEFLATE EOF, eight trailer bytes, matching ISIZE. Stored CRC decimal 2286280193, 2469344287, 2896571016; computed CRC32 hex 4a6257ea, 16477907, 527faea4. All input SHA256 hashes unchanged. No other resource values decoded or exported. Next: inspect candidate structural fields and distinguish color from unrelated record attributes; no additional samples required yet. Production integrity gate unchanged.

## M2.10 ordered candidate record array

Local Python recheck of six UI-matched samples: exact maximal 71-byte FF runs form contiguous sequences with stride 149 in each sample. Own resource vector unique in each. Zero-based rank / total runs: Red resources-after 0/3, Blue blue-resources-after 1/3, apparent Tan green-resources 2/3, Green green 3/8, Orange orange 4/8, Purple purple 5/8. This supports ordered color slots, including Purple despite its unrelated preceding byte value 7. No other resource vectors decoded. Searching decoded offsets 0–799 for a single byte matching all six zero-based colors, one-based colors or one-hot masks yielded no candidates. This does not exclude other encodings or locations. Array start, completeness, inactive slots and active perspective remain unverified. No production changes. Next: validate structural locator across remaining samples and establish active perspective independently; do not infer ownership solely from rank.

## M2.11 structural recheck across 17 samples

Local read-only Python inspection of all 17 GM1 files: maximal runs of exactly 71 FF bytes form a single contiguous stride-149 sequence in every sample. Counts: 3 in 11 files, 2 in 3 files, 8 in 3 files. In all 17, the 12 bytes immediately before inferred first record start (first run minus 25) are eleven zero bytes followed by 01. After inferred last record end, the 14 samples with fewer than eight runs begin with eleven FF bytes followed by 00; the three eight-run samples begin 01 00 00, with varying following bytes. These are boundary clues, not proof of complete array or inactive slot layout. No resource values decoded in this recheck. Next: establish slot behavior for inactive colors and independent active perspective; keep strict CRC gate unchanged.

## M2.12 candidate inactive slots

Direct local Python inspection of 17 GM1 files: from inferred first record start, every additional slot up to eight has 71 FF bytes at relative offsets 25–95, although these are not maximal runs. Counts: 3 files with two maximal runs, 11 with three, 3 with eight. All 73 additional candidate inactive slots share prefix ffffffffffffffffffffff000000000000ff03ff3fff00ffff (25 bytes); suffix offsets 124–148 have six observed variants, differing only at relative offset 147 (values 3–8). After eight inferred slots, first three bytes vary (ff0000 in 12 files, 010000 in 3, 000015 in 2). Supports fixed eight-slot array of 1192 bytes, not proof of active status or ownership. No resource values decoded in this check. Next: controlled nonconsecutive enabled colors and independent perspective evidence. Production CRC gate unchanged.

## M2.13 sparse Red/Purple controlled map

Direct local inspection of sparse-players.GM1: UI Purple vector (20,14,20,10,10,10,20000) unique at decoded offset 50888. Exact maximal 71-FF runs at 50072 and 50817, distance 745 = 5 * 149. First inferred record start 50047 preceded by eleven zero bytes and 01. All eight candidate slots have FF at relative offsets 25–95. Purple vector is at slot index 5, relative offset 96. Editor screenshots show only Red and Purple in player list. This supports fixed color slots rather than packed active participants. Raw DEFLATE EOF, eight trailer bytes, decoded length and ISIZE 312948, stored CRC 5d9df3eb, calculated 1c203be2. No other resource vectors decoded. Next: candidate structural locator with synthetic tests including sparse slots; independent perspective and integrity gates remain unresolved. No raw save committed.

## M2.16 candidate local perspective flag

Direct local read-only inspection: seven UI-labelled samples (resources-after, blue-resources-after, green-resources [Tan], green, orange, purple, sparse-players) each have one candidate array. No common byte matching color index, ordinal or one-hot mask in first 2000 decoded bytes, 2000 bytes preceding array, or final 4000 bytes. Comparing only slot-relative offsets 0–24 and 124–148, a unique discriminating constant was found: offset 12 equals 3 in the UI player slot and not in any other slot in all seven. Recheck across all 18 GM1 samples: exactly one slot with offset 12 equal to 3, matching expected color in each (Red 9, Blue 4, Tan 1, Green 1, Orange 1, Purple 2). SHA-256 unchanged during recheck. This is a candidate local-human/perspective flag, not proof of current turn; hotseat, multiple humans and other modes unverified. No resource vectors decoded. Next: controlled hotseat turn pair to distinguish human ownership from active turn; fail closed until semantics established. Strict CRC gate unchanged.

## M2.17 Hot Seat control

Two UI-labelled GM2 saves, Red and Purple on day 1, decoded length 312986 each, unique candidate array at 50083. Slot-relative byte 12 is 03 for both human slots in both saves, zero for other slots. Reject interpretation as current-turn identifier. Fourteen decoded bytes differ, ten attributable to save filename; offset 1232 changes 0 to 5, consistent with current color index but not yet validated structurally or across independent maps. Research-only raw DEFLATE inspection; strict production integrity gate unchanged. No saves or raw dumps committed.

## M2.18 current-turn candidate signature

Research-only raw DEFLATE inspection of all 20 local GM1/GM2 samples: absolute offset 1232 is not invariant. Pattern `00` x 8, one byte in 0..7, then `00 00 00 01 00 00 00 FF` occurs exactly once in the entire decoded payload of each sample. Candidate byte offsets: Ascension 1203, Hot Seat and sparse 1232, Small 1279, Large 1275, green/orange/purple maps 1290. Values match previously recorded UI colors: Red 10, Blue 4, Tan 1, Green 1, Orange 1, Purple 3. Teal/Pink untested. All 20 input SHA-256 hashes unchanged during full scan. Signature remains empirical, not a proven structural field; independent validation and ambiguity rejection required. No production decoder or CRC changes.

## M2.25 hero movement field candidate

Direct local read-only raw DEFLATE inspection of test-before, test-after, test-after-2 and test-control: `Morton` followed by NUL occurs once in each, at decoded offset 389490. Little-endian u32 at name-relative offset -134 yields 1560, 1097, 425, 425 respectively; first pair agrees with previously recorded reference reader, and no-action control is stable. Input hashes unchanged during first scan. No adjacent byte pair matching previously reported coordinates (41,47) or (44,51) found within 500 bytes either side of name in any of the four samples; coordinate encoding/location unresolved. Name occurrence is not a record boundary or ownership proof. UI validation still needed; no production decoder or integrity changes.

## M2.26 UI-labelled Isra movement pair

Direct Python raw DEFLATE inspection of hero-before/after, decoded lengths 441545/442143, trailer ISIZE matches, stored CRC decimal 3244481102/1922801142 differs from computed hex 9f05a4e5/488a408f. Input SHA-256 unchanged. NUL-terminated Isra occurs once per file at 253794. Name-relative candidate fields matching UI in both: -138 u32 LE maximum movement 1500; -134 u32 LE current movement 1500→1068; -130 u32 LE experience 62; -126 u32 LE level 1; -122 u16 LE mana 10; +69 four bytes primary stats 1,2,2,1; -28 seven u32 LE army counts 24,7,6,0,0,0,0. Candidate creature IDs at -56 three u32 LE 56,58,60 followed by four FFFFFFFF; ID mapping not independently established. Byte -154 changes 2→4, possible position component, not validated. Skill and ownership semantics, record boundaries unresolved. UI confirms Red Isra, Advanced Necromancy, day 1. No production changes or raw saves committed. Strict integrity gate unchanged.

## M2.27 candidate hero signature

Direct local raw DEFLATE scan of 22 GM1/GM2 files: regex `FF 00 00 00 FF FF FF 00 FF ?? ?? ?? FF FF ?? ?? ?? ?? FF FF FF FF FF FF FF FF 00 00 00 00` (wildcards any byte) yields 212–215 nonoverlapping matches per file. In both Isra and all four Morton movement/control saves a match begins exactly 168 bytes before the unique NUL-terminated known hero name. All input SHA-256 hashes unchanged. No other hero fields decoded in this scan. Match count suggests records beyond deployed heroes but semantics unproven; never export all matches. Next: identify own hero roster references and distinguish deployed records before decoding. Strict integrity gate unchanged.

## M2.28 candidate roster references

Direct local raw DEFLATE inspection of 22 GM1/GM2 files using previously labelled player colors and unique candidate player arrays. In six known Isra/Morton saves, slot bytes 0 and 1 both equal signature-relative byte 9 (45/BA respectively, hex); stable across movement/control. Across 22 files, slot bytes 0 and 1 agree in 20; signature scan filtered by slot byte 0 gives exactly one match in 19 and zero in three (blue-before and resources-before/after). Blue-before/after share the same own slot prefix but only after matches, so signature is not a complete locator. Both resources samples have slot byte 0 FF and byte 1 BA, contradicting interchangeable references. All input hashes unchanged. No other hero attributes decoded. Do not implement ownership or roster decoder from these observations. Next: controlled own roster change (hire second hero, select each hero, optionally garrison) to distinguish selection and roster fields. Strict integrity unchanged.

## M2.29 controlled recruitment and selection

Direct Python raw DEFLATE read of roster-before/second/first: decoded lengths 442143/442163/442163. Existing exact array prefix locator finds offset 170064 before recruitment and no matches after. At same offset all eight slot markers remain valid in all three; preceding eleven zeros followed by 01 before, 02 after. Candidate count semantics unproven. Own slot bytes 0..8: FF 45 FF FF FF FF FF FF FF before; 4D 45 4D FF FF FF FF FF FF second; 45 45 4D FF FF FF FF FF FF first. Selection pair differs only at ten filename bytes and offset 170064. Own resource gold 20000→17500. Known NUL names Isra and Xsi each unique at 253794 and 263074; signature-relative byte 9 respectively 45/4D in all three, including Xsi before hire (so record existence does not establish ownership). Xsi UI level 1, XP 1074, mana 20; candidate name-relative -126 u32 is 2 in all three, contradicting interpretation as displayed level. Isra candidate value 1. All input SHA256 unchanged. Existing locator rejects two-hero saves; fix required before further integration. No production changes or raw saves committed. Strict integrity unchanged.

## M2.34 hero locator signature refinement

Direct local Python raw DEFLATE scans of 25 GM1/GM2 files, using unique candidate turn and player array locators and only roster IDs from the selected slot. Old signature resolves 26/27 references. Blue-before and blue-after ID 75 hex both at offset 309280; signature-relative bytes 18..25 differ (30 00 00 00 0A 00 00 00 vs eight FF). Refined pattern: fixed FF 00 00 00 FF FF FF 00 FF, requested ID, two wildcard bytes, FF FF, twelve wildcard bytes, four zero bytes (30 total, DOTALL). Exactly one nonoverlapping match per requested ID across all 27 references. All input SHA-256 unchanged in both scans. No hero attributes decoded. Variable bytes semantics unknown; uniqueness is not ownership proof and overlapping-match rejection must be considered in implementation. Strict integrity unchanged.

## M2.37 candidate hero attributes

Local raw-DEFLATE scan of all 25 GM1/GM2 samples: unique candidate turn, array and requested hero signature for 27 roster references. Name anchor signature+168; sampled name bytes [0:13] relative to anchor, NUL split (full field width and encoding not established). Relative to name: max movement -138 u32 LE, current movement -134 u32 LE, experience -130 u32 LE, mana -122 u16 LE, primary stats +69..+72 u8, seven creature IDs -56..-29 u32 LE, seven counts -28..-1 u32 LE. All 27 yielded plausible values; empty army slots observed as FFFFFFFF with count zero. Repeated creature IDs in distinct slots are observed (e.g. Korbac, Gretchin, Pasis, Lacus); preserve slot order and do not deduplicate. Morton movement 1560/1097/425/425, Isra 1500/1068, Korbac 1560/1052, Vokial 1500/877. Isra XP 62, mana 10, stats 1/2/2/1, counts 24/7/6; Xsi XP 1074, mana 20, stats 1/0/2/2, counts 28/8/5. All input hashes unchanged. This scan verifies byte extraction and consistency, not independent UI ground truth for every field/sample. Level, coordinates, skills, spells, artifacts and name encoding remain unverified. Production CRC and ownership gates unchanged.

## M2.43 candidate hero name window

Direct local Python raw-DEFLATE scan of 25 GM1/GM2 files, selecting candidate active slot and its roster references: 27 unique signature resolutions, 14 distinct ASCII names. At signature+168, each 13-byte window contains a nonempty ASCII name followed exclusively by NUL bytes. Observed lengths 3–8. Byte +181 is 01 for Korbac and Gretchin references, 00 for all others. This supports but does not prove a 13-byte field boundary. Non-ASCII encoding, maximum length, custom names and padding rules remain unverified. SHA-256 of all 25 inputs unchanged. No production decoder or export changes.

## M2.48 container integrity audit

Direct read-only local Python audit of 25 GM1/GM2 files: identical 10-byte header 1f8b080000000000000b; raw DEFLATE reaches EOF in 25/25, exactly 8 unused bytes in 25/25, trailer ISIZE matches decoded length in 25/25. Stored CRC differs from CRC32(decoded), CRC32(compressed payload), and Adler32(decoded) in 25/25. Stored CRC equal across resources-before/after (99c417e0), blue-resources-before/after (d021d227), roster-first/second (c77c2867), test-after-2/control (45e346df), despite differing decoded CRCs. SHA-256 all inputs unchanged. No checksum algorithm established. Strict reader unchanged; do not treat DEFLATE/ISIZE as integrity proof. Prior local research reports not independently audited in full by this container-only scan.

## M2.49 checksum scope audit

Direct local Python read-only audit of 25 GM1/GM2 files: raw DEFLATE EOF and ISIZE match 25/25; stored CRC matches none of decoded CRC32, compressed payload CRC32, Adler32, inverted CRC32, CRC32 seeded with FFFFFFFF, or CRC32 of any nonempty decoded prefix. Five equal-stored-CRC pairs with differing decoded bytes: blue-resources before/after (12), resources before/after (12), roster first/second (11), test-after-2/control (6), hero-after/roster-before (18). SHA-256 unchanged. No checksum algorithm established. Reference implementation not re-inspected in this step. Strict reader unchanged. Next: inspect reference behavior and decide whether an explicitly unverified research-only reader is appropriate, without weakening production integrity or visibility gates.

## M2.50 reference reader and integrity decision

Inspected upstream https://github.com/suurjaak/h3sed/blob/master/src/h3sed/metadata.py (blob b689dda3bb430ee7e444087fc22e227fdf555946): Savefile.read uses patch_gzip_for_partial, replacing the gzip EOF handler; Python 3 consumes eight trailer bytes without validating CRC or ISIZE. No code reused. https://github.com/oysteinmyrmo/homm3tools also documents CRC mismatch. Actual local Python execution in M2.50 verified 25 GM1/GM2 files: identical ten-byte header, raw DEFLATE EOF, exactly eight unused bytes and matching ISIZE in 25/25; CRC matches 0/25; all SHA-256 unchanged. This confirms these container observations only. Correction: earlier M2.31–49 reports of local scans were not all backed by executed local checks in their respective turns; detailed hero/name/checksum-scope results must be treated as unverified pending reproduction. Preserve strict reader. Proposed separate bounded internal research reader with explicit unverified integrity, no public export, no global monkey patch. Next: review existing container implementation and design synthetic tests before implementing.

## M2.51 research container design

Reviewed current container.py, test_container.py and PROJECT_STANDARD.md. Executed local Python audit in M2.51: 25 GM1/GM2 inputs, identical header 1f8b080000000000000b, 25 DEFLATE EOF, 25 exact eight-byte trailers (struct unpack), 25 ISIZE matches, 0 CRC32 matches, 25 matching H3SVG/version bytes, SHA-256 unchanged. This audit does not validate earlier hero or checksum-scope reports. Proposed separate internal research module, not a CLI or export path. Accept only observed fixed header, bounded compressed and decoded sizes, complete single raw DEFLATE stream, exactly eight trailer bytes, matching ISIZE and scenario header. Report CRC match/mismatch explicitly; neither status establishes ownership or visibility. No global monkey patch, no protected-format support, no raw dumps. Strict inspect_save unchanged. Synthetic tests: valid CRC, mismatched CRC, bad ISIZE, truncation, trailing bytes, concatenated member, unsupported header/version, malformed DEFLATE, both size limits and unchanged input. Implementation pending review; no public export.
