# Spirit healer location catalogue

`SpiritHealers.lua` is a generated, standalone catalogue loaded by `Mapperly.toc`. The root `SpiritHealers.lua` adapter projects its locations into Mapperly's standard map markers using the approved winged spirit icon. **Settings > Layers > Spirit healers** controls display: Show defaults on for zone maps, and Continents defaults off. Both choices persist across reloads and updates. The Filters toolbar button opens the same layer controls. Existing installations receive these defaults without resetting other layer preferences.

## Current coverage

- 81 unique outdoor NPC locations with the effective SPIRITHEALER flag (`0x4000`): 39 in Eastern Kingdoms (world map 0), 38 in Kalimdor (1), and 4 on Zephras Isle (2991).
- One additional player-confirmed release location in Riverglades, UI map 2548: **75.978654623032, 54.541665315628 percent**. Mosswick supplied identical API results before and after release on 30 November 2026 and confirmed arrival at the spirit healer with a player-coordinate screenshot of 76.0, 54.5. This is a release position, not a separately measured NPC centre.
- One further community interaction location in Riverglades: **62.03, 83.62 percent**. Total: **83 locations**. The latest observed build is 1.60.1.71139. The independent interaction near **75.95, 54.59** corroborates Mosswick's release position and is not a duplicate marker.
- 163 linked outdoor safe locations retained separately as `graveyardCandidates` in the audit JSON only. They must not be presented as 163 additional spirit healers. These can include stale or later-expansion records on the same continents.
- Four distinct linked safe-location IDs have no corresponding `world_safe_locs` row in this snapshot (across all maps).

**This catalogue is incomplete.** The snapshot has no NPC or safe location within 1,900 yards of the confirmed Riverglades release position. Other custom-zone omissions remain possible. The copied build 70959 CASC root did not expose either tested WorldSafeLocs FileDataID (1369425 or legacy 841731), so native safe-location extraction did not fill that gap. Neither NPC counts nor graveyard counts establish complete coverage of the live realm.

Newer SQL is not automatically stronger evidence: the pinned ForeverCore Riverglades graveyard updates explicitly label their town positions estimated/inferred. Those estimates are not imported. See `docs/spirit-healer-source-research.md` for the source comparison, exact pinned paths and the distinction between addon coverage claims and verified reusable data.

## Community supplement

Data from [Efficient Games](https://efficient.games), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

- Original repository: [JIVESCORP/eg-link-output-wowf](https://github.com/JIVESCORP/eg-link-output-wowf/tree/7ade9ee34008a898c5ae9eba388e0b2017b6fcf8).
- Pinned commit: `7ade9ee34008a898c5ae9eba388e0b2017b6fcf8`.
- Select `npcs.json` in `data/wowf/<build>/`, retaining only NPC 6491 or records with an explicit `SpiritHealer` interaction. Each reduced file retains original metadata and the full source file's SHA-256.
- Upstream says these are the **player's positions when a window opened**, not measured NPC spawn centres. We retain that distinction in `source="community-interaction"`.
- Changes: reduced records, rejected prelaunch positions, checked native map/instance and coordinate agreement, converted north/east axes, deduplicated near existing points, added source labels and an audit trail.
- All 35 input positions are accounted for: five from builds before 70755 are excluded as prelaunch; 29 corroborate existing points; one adds the second Riverglades location. Newest builds are processed first. Observations within 15 yards of an existing location corroborate it instead of creating a marker; exact snapshot and player-confirmed release positions remain intact. Fifteen yards is an explicit merge heuristic for interaction offsets, not proof that adjacent healers cannot exist.
- World/map coordinate agreement must be within two yards using frozen native `Data/Crossings.lua` map bounds. Every accepted point passes; observed discrepancies are below one yard. Tests compare frozen geometry against the current native data.
- Full licence: `Libs/SpiritHealers-Community-CC-BY-4.0.txt`. World of Warcraft game content remains Blizzard Entertainment's property. The community licence covers Efficient Games' compilation and player observations, not Blizzard's underlying content.

The reduced input is `tools/data/spirit-healer-community.json`. Normal builds are offline. To refresh that input from the pinned source, explicitly run `python tools/import_spirit_healer_community.py` with network access and development Lupa installed. This importer records native map geometry and upstream hashes and saves the full licence. It imports original community observations, not WaypointTracker's mixed-source database.

## Source and reproduction

Same source and GPL version 2 attribution as `Services.lua`:

- [TrinityCore Forever snapshot, 2026-10-14](https://github.com/Karrz1/TrinityCore/releases/tag/forever-tdb-2026-10-14), TrinityCore contributors.
- Archive: `TDB_full_forever_2026_10_14.7z`, SHA-256 `373cdca7963927d4d67933032b4b858a811eae0af960d4de4ff19833a88d4f41`.
- Input: `TDB_full_world_forever_2026_10_14.sql`, SHA-256 `3357f62451dcdef27123243c83c76a1a2e3251cf730aea01abf2f7f3d776d341` (verified by the generator).
- Tables: `creature_template`, `creature`, `graveyard_zone`, `world_safe_locs`.
- Player supplement and its evidence: `tools/data/spirit-healer-observations.json`.
- License: `Libs/Forever-Services-COPYING.txt`. No other addon's database or implementation was imported.

With the existing source SQL at `assets/services-source/`, run from the repository root:

```powershell
python tools/build_spirit_healers.py
python tests/spirit_healers_builder.py
```

Outputs are deterministic `Data/SpiritHealers.lua` and the readable `Data/SpiritHealers-audit.json`. The runtime Lua excludes graveyard candidates and detailed community evidence; those remain in the audit JSON. The generator performs no downloads, client writes, or SavedVariables changes. The source archive can be obtained using the instructions in `Services-SOURCES.md`.

## Selection and coordinate contract

Use the spawn's NPC flags when supplied; otherwise inherit template flags. Require the SPIRITHEALER flag rather than matching NPC names (which also finds test/unused NPCs). Restrict to world instances 0, 1 and 2991. Exclude explicit phase IDs/groups/flags, terrain swaps and nonzero spawn difficulties. Collapse identical world positions, preserving height. Snapshot event/pool conditions are not resolved; future map integration should audit these before claiming unconditional live availability.

Snapshot locations have `instance`, `worldX` (SQL `position_y`, east), `worldY` (SQL `position_x`, north), and `z`. Project with HereBeDragons using its east/north contract. Observed locations instead have `mapID`, `x`, `y` in normalized map coordinates; do not swap their axes or treat UI map IDs as world instance IDs. Each location has a stable namespaced ID and source type.

`factionStatus="unknown"` is deliberate. A neutral NPC faction does not establish which faction is sent to a graveyard. This snapshot's `graveyard_zone` table contains only ID, GhostZone and Comment, without faction restrictions. Future display should not invent Alliance/Horde eligibility from those fields. No default faction filtering can yet be justified.

All 83 catalogue locations are available from first install without discovery or another addon. Unknown faction eligibility does not hide markers. Hover shows the healer name and coordinates, and the existing Alt-right-click navigation shortcut applies. This exposes the current catalogue; it does not establish complete coverage of the live realm. Additional independently sourced missing locations and custom-zone validation are still needed to close that gap.
