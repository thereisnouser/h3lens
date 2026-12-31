# Roadmap

## M0 — project setup
- [x] Compare upstream candidates and licensing
- [x] Agree on H3Lens name and independent parser architecture
- [x] Create repository; approve public visibility and MIT licensing
- [x] Review initial project documents and confirm next research scope

## M1 — format research and reproducible baseline
- [x] Recover authorized experimental prototype and reference sample; distinguish original code from third-party code.
- [x] Review h3sed MIT-licensed parsing techniques and provenance; test its actual reference-save compatibility without using editor operations (cross-parser agreement, not an independent in-game verification).
- [x] Repeat reference container and candidate faction/resource layout checks on a fresh movement pair; identify candidate exploration block.
- [ ] Establish container integrity semantics and validate player perspective, date and own-state fields against UI ground truth; test the visibility candidate on another controlled pair.
- Establish synthetic/minimal test fixtures without shipping game assets or raw saves.

## M2 — read-only own-state export
- Initialize uv project and checks.
- Implement verified minimal decoder for own heroes, armies, cities and resources.
- Define JSON schema version, validation and CLI errors.
- Verify with in-game screenshots and immutable input hashes.

## M3 — visibility research and MVP completion
- Identify explored-area and visibility semantics by controlled experiments, including changes in observed state and player perspective.
- Export only confirmed accessible terrain/objects and allowed attributes; exclude hidden details even for visible objects.
- Negative tests: undiscovered and hostile private state changes cannot leak through snapshot output.
- Validate complete MVP with HotA 1.8.1 single-player scenario saves. Document unsupported cases.

## Later
Additional supported versions, campaign/multiplayer (only after explicit visibility and fair-play constraints), ergonomic options and optional interface. No automatic ChatGPT upload in MVP.

## Parallel development while verification is blocked

The integrity and visibility requirements above remain mandatory release gates. Research candidates never authorize public export. Development may proceed independently on synthetic schema fixtures, field semantics, rejection tests and controlled UI comparisons. No public save-to-JSON CLI or successful verification constructor until the evidence requirements in docs/VERIFICATION.md are satisfied. Prioritize reproducible experiments over repeated checksum guesses. Track unresolved integrity separately from candidate decoding progress.
