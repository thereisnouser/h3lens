# Verification boundary

Status: design; no public export authorized.

## Invariants

- CandidateSnapshot is research data, not proof of ownership or visibility.
- Strict container integrity is mandatory under the current project policy.
- Unknown format, ambiguous ownership, or unknown visibility fails closed.
- Matching candidate indices is consistency, not independent ownership evidence.
- No caller-supplied boolean or unchecked constructor grants export authorization.
- No raw bytes, hidden state, or diagnostics derived from hidden state in public JSON.
- Research reader must not be substituted for strict validation.

## Required evidence

1. Integrity: validated container semantics for the supported format. The observed CRC discrepancy remains unresolved.
2. Ownership: independently established active player and owned hero references, including hotseat and ambiguous cases.
3. Visibility: explicit allowlist of verified fields, with negative tests for unrelated state and metadata.
4. Integration: synthetic and authorized local corpus checks, including UI comparison.

## Implementation sequence

Resolve integrity semantics and establish ownership evidence before implementing a successful verification path. Define rejection tests first. Do not introduce a VerifiedSnapshot constructor or public CLI that can accept unverified candidates. A permanently rejecting placeholder alone is not a working prototype.

## Scope

Initial export target: active player, seven resources, owned hero names, verified numeric attributes and army counts. Creature identifiers require separate semantic validation. Towns, map, skills and artifacts remain outside this initial target.


## Partial UI observations

Research-only observations may explicitly mark unavailable individual fields as null. Missing required keys remain invalid. Null means unobserved, not a candidate-derived default or a successful comparison. Report matched, mismatched and skipped checks separately; reject zero observed checks and return failure for any mismatch. Keep roster and player identity mandatory to bind observations to the intended candidate. Empty army slots remain distinct from unobserved army types; do not overload their existing null representation. Partial matches cannot authorize public export or establish full field accuracy. Preserve aggregate-only output and input hash checks.
