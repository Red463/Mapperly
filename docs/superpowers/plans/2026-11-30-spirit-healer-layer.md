# Spirit healer map layer implementation plan

**Goal:** Display the existing 83-location catalogue with the approved icon and standard saved map-layer controls.

**Architecture:** A small `SpiritHealers.lua` adapter projects catalogue locations to the requested map using HereBeDragons. `Services.lua` includes those pins in the existing aggregation; native pin acquisition, navigation shortcuts and filtering remain shared. Zone display defaults on and overview display defaults off, matching other service layers. Unknown graveyard faction eligibility does not hide markers.

**Tech stack:** Lua 5.1, native MapCanvas, embedded HereBeDragons, Python/Lupa offline fixtures.

- [x] Add a failing integration regression covering load order, initial visibility, exact Riverglades coordinates, world projection, unavailable mapping retry, faction independence, icon selection, saved filter controls and settings layout.
- [x] Add the adapter and TOC entries; register `spirithealer` in categories, texture lookup and layer labels; increase Settings height and footer offset to fit nine rows.
- [x] Run focused and core regressions, verify data checks and whitespace; inspect the final diff. Document the layer and its coverage without claiming a complete live catalogue.

Validation: `tests/spirit_healers_map.py` (includes core checks), `tests/spirit_healers_builder.py`, `tests/combat_pin_input.py` and `tests/combat_map_open.py` passed. Read-only independent review found no actionable issues. Live game rendering remains for Mosswick to verify.

Use the current checkout because the approved icon and catalogue are existing local work here. Preserve unrelated diagnostic changes. No commit, packaging, publication or installed-client writes are requested.
