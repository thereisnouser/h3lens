# Roadmap

## 1. Own-player state

- [x] Bounded container inspection and binary reader.
- [x] Experimental player resources, hero roster, attributes and armies.
- [x] Experimental town locator.
- [ ] Town state, buildings and recruitment validated against controlled observations.
- [ ] Establish container integrity, active-player and ownership semantics.

## 2. Visible map

- [ ] Establish exploration and visibility mask boundaries, orientation and player/layer bits.
- [ ] Identify which objects and attributes are accessible to the player.
- [ ] Prove that changes to hidden state cannot affect the exported snapshot.

## 3. First release

- [x] Draft own-state schema and synthetic serialization tests.
- [ ] Verified snapshot construction and local JSON export CLI.
- [ ] End-to-end checks on authorized HotA 1.8.1 single-player saves.
- [ ] Document supported fields, limitations and error behavior.

Integrity, ownership and visibility are release requirements, not optional features. See [verification](docs/VERIFICATION.md).

Later: additional game versions, campaign and multiplayer support subject to verification, and an optional interface. No game automation or save editing.
