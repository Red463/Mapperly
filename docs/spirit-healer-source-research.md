# Spirit healer source investigation — 30 November 2026

**14 December update.** The [refreshed catalogue](../Data/SpiritHealers-SOURCES.md) covers 84 locations. The latest sample adds a Zephras Isle interaction at 46.67, 41.33. The numbers below describe the original November investigation.

## Finding

No source inspected here establishes a complete, independently validated, reusable list of every live Forever spirit healer. Wider collections exist, but counts and claims of completeness are not proof. Original player observations are the strongest supplement to Mapperly's older server snapshot. Newer server SQL contains explicitly estimated custom-zone locations and must not automatically override live evidence.

## Existing addons

| Source | Author's stated coverage | Reuse evidence | What is unverified |
| --- | --- | --- | --- |
| [SpiritSpawn](https://www.curseforge.com/wow/addons/spiritspawn) | 103 healers in 46 zones, including Riverglades, Zephras Isle and Mount Hyjal; learns from deaths and manual recording. | CurseForge lists All Rights Reserved. No independent permission to redistribute the catalogue was established. | The author says predictions use graveyard links, but the listing does not identify a pinned original dataset or establish that all 103 points were observed live. |
| [HandyNotes: Spirit Healers](https://www.curseforge.com/wow/addons/handynotes-spirithealers) | 84 healers on 43 maps, with graveyard names and faction filtering. | CurseForge lists All Rights Reserved. No permissive data licence was established. | The listing does not explain where its coordinates or faction assignments came from, nor independently prove the claim that it shows every healer. |

These are useful comparison targets, not sources imported into Mapperly by this investigation. SpiritSpawn's Source link resolved to a CurseForge `/source` page rather than establishing a publicly licensed upstream dataset.

## More promising original observation source

[WaypointTracker's attribution](https://github.com/sanjaygbhat/wowforever-waypoint-tracker/blob/28cc7513a23a5abf9fad27be5fbb4fe5a8b0156b/WaypointTracker_Data/THIRD-PARTY-LICENSES.txt) identifies original Efficient Games observations rather than claiming that its MIT project licence covers all underlying data. It explicitly describes these as interaction positions, not certified NPC spawn centres. Its [service builder](https://github.com/sanjaygbhat/wowforever-waypoint-tracker/blob/28cc7513a23a5abf9fad27be5fbb4fe5a8b0156b/tools/build_services.py) handles Spirit Healer NPC 6491 as a multi-position identity.

The original source is [Efficient Games' EG Link output](https://github.com/JIVESCORP/eg-link-output-wowf/tree/7ade9ee34008a898c5ae9eba388e0b2017b6fcf8), with its [CC BY 4.0 licence](https://github.com/JIVESCORP/eg-link-output-wowf/blob/7ade9ee34008a898c5ae9eba388e0b2017b6fcf8/LICENSE). Licence/attribution must accompany any extract, with changes identified. The licence does not establish complete geographic coverage or grant additional rights in Blizzard-owned game content.

## Mapperly comparison result

The pinned original data's 17 `wowf` NPC files contain 35 spirit healer interaction positions. Five prelaunch points are excluded; 29 points corroborate existing markers within the documented 15-yard interaction-offset heuristic; one adds a distinct Riverglades location at **62.03, 83.62**. See the original [build 71139 NPC records](https://github.com/JIVESCORP/eg-link-output-wowf/blob/7ade9ee34008a898c5ae9eba388e0b2017b6fcf8/data/wowf/1.60.1.71139/npcs.json). A second point at **75.95, 54.59** independently corroborates Mosswick's release location without adding another marker. Native map/world geometry agrees within one yard for all accepted points.

The resulting Mapperly catalogue contains **83** locations, up from 82. It remains explicitly incomplete. `Data/SpiritHealers-audit.json` records every input point, exclusion, match and addition; `Data/SpiritHealers-SOURCES.md` describes reproduction and attribution. No restricted addon catalogue or inferred town placement was imported. The original player-fact file `data/players/forever/enUS.json` in [salty-max/wow-data at 78a7887](https://github.com/salty-max/wow-data/blob/78a7887ceca1498391bc6d38ab6a0b59382ebd3e/data/players/forever/enUS.json) was also checked and supplied no Spirit Healer/6491 facts; its mixed-source generated databases were not imported.

## Newer ForeverCore SQL: important limitation

The current `forever` branch was inspected at [commit fed11fd51575fec66f5a15aa431d5c22491b6823](https://github.com/Karrz1/ForeverCore/tree/fed11fd51575fec66f5a15aa431d5c22491b6823), whose [COPYING](https://github.com/Karrz1/ForeverCore/blob/fed11fd51575fec66f5a15aa431d5c22491b6823/COPYING) supplies GPL version 2. Compared with Mapperly's 14 October snapshot, it has later graveyard changes, but their comments show why newer does not always mean more accurate to the live realm:

- [10 November Riverglades additions](https://github.com/Karrz1/ForeverCore/blob/fed11fd51575fec66f5a15aa431d5c22491b6823/sql/custom/world/2026_11_10_74_world_forever_riverglades_graveyards.sql) add four town graveyards/healers. The source explicitly labels positions estimated, says real release points were unavailable and places them near existing town NPCs. These are emulator additions, not evidence of four live healers.
- [17 November alternative set](https://github.com/Karrz1/ForeverCore/blob/fed11fd51575fec66f5a15aa431d5c22491b6823/sql/custom/world/2026_11_17_13_world_forever_riverglades_graveyards.sql) adds three inferred town locations. The [subsequent deduplication](https://github.com/Karrz1/ForeverCore/blob/fed11fd51575fec66f5a15aa431d5c22491b6823/sql/custom/world/2026_11_17_15_world_forever_riverglades_graveyards_one_set.sql) removes that extra set and retains the four earlier locations, with an inferred relocation near Farholde's gryphon master. It still does not supply live confirmation.
- [Turner's Logging Camp height correction](https://github.com/Karrz1/ForeverCore/blob/fed11fd51575fec66f5a15aa431d5c22491b6823/sql/custom/world/2026_11_17_16_world_forever_turners_logging_camp_graveyard_on_the_ground.sql) fixes those estimated coordinates to the emulator's probed terrain. Terrain compatibility does not validate the original healer placement.
- [Shen'dralas links](https://github.com/Karrz1/ForeverCore/blob/fed11fd51575fec66f5a15aa431d5c22491b6823/sql/custom/world/2026_11_10_72_world_forever_shendralas_graveyards.sql) link the new zone to two existing Desolace graveyards. This is not a new healer catalogue.

Recommendation: retain observed Forever locations with per-record provenance, compare/cluster duplicate observations carefully, keep faction eligibility separate from NPC friendliness, and mark coverage as unproven until an explicit zone-by-zone audit closes the gaps. Do not add inferred town healers merely to match another collection's count.
