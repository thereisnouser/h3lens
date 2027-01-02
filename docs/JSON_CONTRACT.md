# Draft own-state JSON contract

Status: design only. No public export authorized. Version 1.0 is proposed, not released. See the [draft schema](../src/h3lens/export/own-state-v1.schema.json) and [synthetic example](../tests/fixtures/own-state-v1.synthetic.json).

The root contains schema_version and player. Player contains index (0–7), resources (wood, mercury, ore, sulfur, crystal, gems, gold), selected_hero_id (integer or null), and heroes (array). Each hero contains id, name, experience, mana, movement, max_movement, primary_skills (attack, defense, spell_power, knowledge), and army (exactly seven positions). Each army position is null or an object with creature_id and count.

All fields are required. Reject additional properties at every object boundary. Numeric fields are integers, not booleans; resources, experience and movement are unsigned 32-bit, mana unsigned 16-bit, primary skills unsigned 8-bit. Player index is 0–7; hero IDs are 0–254 under the current candidate roster layout; creature IDs exclude the empty sentinel 4294967295; occupied stack counts are 1–4294967295. Names must be nonempty. Hero IDs must be unique and a non-null selected hero must occur in the roster. Cross-field constraints require semantic validation in addition to JSON Schema. No invented defaults or unknown creature names.

Seven army positions preserve ordering. Creature IDs are provisional until their semantics are verified; no public output may include unverified IDs. Do not infer level, maximum mana, date or ownership from candidate data. No raw bytes, file paths, hidden state, or hidden-derived metadata.

Develop schema and synthetic validation fixtures independently of save parsing. Do not connect CandidateSnapshot to a public serializer or CLI. Integrity and ownership gates in VERIFICATION.md remain mandatory.
