# Development status

Updated: 2027-01-02

## Implemented on main

- Strict, bounded gzip and scenario-header inspection.
- A separate, bounded research decoder with explicit CRC status.
- Candidate player selection, resources, hero roster, hero names, attributes and armies.
- Candidate town record locator.
- Draft own-state JSON schema and serializer for synthetic data.
- Aggregate corpus/checksum diagnostics and UI observation comparison.
- Automated lint, format and unit-test checks on Python 3.12 and 3.13.

Town state composition is in [PR #30](https://github.com/thereisnouser/h3lens/pull/30), not yet on main. Town buildings, recruitment, map visibility and public export are not implemented.

## Validation and limitations

| Check | Result |
| --- | --- |
| Synthetic suite at the town locator milestone | 294 passing tests |
| Most recent user-reported corpus run | 31/31 research containers and candidate snapshots; all inputs unchanged; zero I/O errors |
| Standard gzip CRC in that corpus | 0/31 matches |
| User-reported Isra and Xsi UI comparisons | 72 matches, 0 mismatches, 4 skipped across two saves |

The corpus and UI results are user-reported; the exact checkout and corpus manifest were not independently established. Candidate decoding and matching observations do not prove full format compatibility, ownership or visibility. Earlier development notes contain local-execution claims without supporting records; they are not validation evidence unless independently reproduced. See the original log and its explicit corrections below.

## Next

1. Validate town ID/owner linkage, garrison and recruitment against controlled UI observations.
2. Resolve HotA container integrity semantics; retain strict rejection until established.
3. Establish player ownership and exploration/visibility semantics with negative controls.
4. Finish and test the verified snapshot and local export interface.

See [roadmap](ROADMAP.md) and [verification requirements](docs/VERIFICATION.md).

## Research history

The full chronological [development log at the pre-cleanup revision](https://github.com/thereisnouser/h3lens/blob/e4f0292f102439350ada6900405867f08b8d9406/PROGRESS.md) remains available, including experimental results, CI references and evidence corrections. This status page summarizes the current state rather than duplicating that history.
