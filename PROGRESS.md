# Progress

Updated: 2026-12-31

## Current phase
M0 — organization. Initial repository and documentation are being established before implementation.

## Agreed
- H3Lens is the project name; one public repository, MIT license.
- Independent read-only parser inside H3Lens, not a fork of an existing editor.
- Reference h3sed (MIT) where justified; no dependency or code reuse decision made yet.
- JSON export is limited to the selected player's accessible state. Unproven fields are excluded.
- Python, uv, Ruff, pytest, strict Senior Code Review.

## Prior experimental work (reported, not independently reproduced here)
HotA 1.8.1, classic All for One map: experimental prototype extracted own heroes, armies, towns and resources. Compatibility issues were observed in the earlier third-party parser. Explored-territory mask has not been verified. No prototype code or save data has been incorporated into this repository.

## Verified research
- mkalinowski2/h3save-parser: no license declared; generated parser source. Do not adopt its code.
- suurjaak/h3sed: Python, MIT, v4.3 (2026-11-16); provides hero/town/faction parsing and library interface. Exact HotA 1.8.1 compatibility and visibility support remain unverified.
- Other editors considered: cysun/Heroes3Editor (C#, archived, no declared license), vlucas/homm3-savegame-editor (TypeScript, no declared license).

## Next step
M1: obtain/review the experimental prototype and authorized local save, confirm provenance, establish a reproducible read-only baseline, then investigate field and visibility semantics with controlled samples. No production implementation before research scope is agreed.

## Open questions
- Exact supported container/version signatures and field layouts.
- How player perspective and explored/visible tiles are represented; which visible object fields the UI actually reveals.
- Whether h3sed code reuse is technically justified.
- Timing of the first usable release; licensing and public repository are agreed.
