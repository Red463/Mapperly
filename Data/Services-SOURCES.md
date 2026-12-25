# Standalone service-location dataset

`Services.lua` contains 55 inn locations and 109 mailboxes. The snapshot supplies 46 inns and all mailboxes. Nine additional inns have `source="Community"`. The addon performs no downloads and imports no other addon at runtime. Questie and QuestieDB are not data sources for this dataset.

## Light's Hope Chapel review, 23 December 2026

The October snapshot places Jessica Chambers (NPC 16256, creature GUID 20054188) at 71.8, 48.5 on Forever map 1423. A player found her missing at the chapel. [Wowhead Forever comments](https://www.wowhead.com/forever/npc=16256/jessica-chambers#comments) also report her absence. The inn and vendor generators skip this specific spawn until it can be confirmed. A real inn interaction can still add a personal discovery.

The [Wowhead map](https://www.wowhead.com/forever/npc=16256/jessica-chambers) shows 81.4, 58.2 and 81.6, 58.0. Nearby [Leonid](https://www.wowhead.com/forever/npc=11036/leonid-barthalomew-the-revered) appears at both 71.8, 48.4 and 81.6, 57.8. [Georgia](https://www.wowhead.com/forever/npc=12636/georgia) and [Khaelyn](https://www.wowhead.com/forever/npc=12617/khaelyn-steelwing) show the same offset. Copying Jessica's percentages directly onto the Forever map would move the pin roughly 500 yards from the chapel.

Across 13 [Efficient Games NPC datasets](https://github.com/JIVESCORP/eg-link-output-wowf/tree/main/data/wowf) from 70790 through 71542, 45 of the original 56 innkeepers had a recorded interaction within 16 yards of the bundled location. Eleven, including Jessica, lacked observations. Lack of observations alone does not justify removing a service.

## Additional inns reviewed 14 December 2026

The [Forever innkeeper directory](https://khorium.pro/guide-view.html?slug=wow-forever-innkeeper-locations) was cross-checked against individual NPC records and interactions. The [Drunken Dwarf account](https://lostwow.com/ForeverDrunkenDwarf.shtml) disputes hearthstone binding at Agriel Firebrew, so that entry remains excluded.

Data from [Efficient Games](https://efficient.games), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [pinned NPC files](https://github.com/JIVESCORP/eg-link-output-wowf/tree/cc1a3c7a35079b9d1b5e4fdbbd742d7fbaad036a/data/wowf) record where a player opened a window. For each of the following inns the selected build's `npcs.json` records a Binder interaction or an explicit offer to make the inn home. One interaction point per NPC is retained in north/east order, except Kurll where the existing vendor spawn fixes the location for both roles. Faction access was checked separately against the directory.

| NPC | Map | Access | Evidence |
| --- | --- | --- | --- |
| Kurll (3621) | Azshara | Horde | 70959 and [Foreverbase](https://foreverbase.org/en/db/npc/3621/) |
| Sebelia (243815) | Mount Hyjal | Both | 71091 |
| Ortak Lomgok (244512) | Mount Hyjal | Horde | 71091, second position |
| Innkeeper Zizplink (255894) | Riverglades | Both | 71139, first position |
| Innkeeper Toka (256675) | Riverglades | Horde | 70938 |
| Barracks Master Harlan (257595) | Riverglades | Alliance | 71309 |

Three further approximate zone positions were converted with `Data/Crossings.lua` using north minus height times normalized Y and west minus width times normalized X.

| NPC | Map and percent | Access | Additional references |
| --- | --- | --- | --- |
| Berdun Cliffbrew (240482) | Azshara 12.4, 77.2 | Alliance | [Forever Guide](https://guide.wow4ever.se/en/npc/240482) |
| Caitir Flinthew (258380) | Mount Hyjal 15.6, 50.4 | Alliance | [Azeroth Wiki](https://azeroth.wiki/forever/map/mount-hyjal/caitir-flinthew), [Out of Games](https://outof.games/realms/forever/npc/258380-caitir-flinthew/) |
| Adarien (252691) | Shen'dralas 42.3, 69.6 | Both | [Warcraft Forever Wiki](https://warcraftforever.wiki/wiki/Adarien), [Forever Wiki](https://www.foreverwiki.net/w/Adarien/) |

The reduced records are in `COMMUNITY_INNS` in the bundled generator. The full community licence is in `Libs/SpiritHealers-Community-CC-BY-4.0.txt`. Run `python tests/marker_coverage.py` to check projections and access.

## Spawn source

- Project: [Karrz1/TrinityCore, Forever branch](https://github.com/Karrz1/TrinityCore/tree/forever).
- Snapshot: [Forever TDB 2026-10-14](https://github.com/Karrz1/TrinityCore/releases/tag/forever-tdb-2026-10-14).
- Archive: `TDB_full_forever_2026_10_14.7z`.
- SHA-256: `373cdca7963927d4d67933032b4b858a811eae0af960d4de4ff19833a88d4f41`.
- Tables: `creature`, `creature_template`, `gameobject`, `gameobject_template`, `gameobject_template_addon`.
- Inn selection: effective NPC flags include INNKEEPER (65536).
- Mailbox selection: game-object type 19.
- World maps: 0, 1 and 2991 (Zephras Isle). Instances and other map IDs are excluded.
- Explicitly phased records are excluded. Duplicate identical template/world positions are collapsed.
- License/attribution: TrinityCore contributors; GPL version 2. See `Libs/Forever-Services-COPYING.txt`. Original source and the reproduction script are provided alongside the generated Lua data.

## Coordinate and faction validation

Spawn coordinates remain in game world north/east units. At runtime the embedded HereBeDragons library projects them through the selected Forever map's native geometry; there is no Classic-percentage-to-Forever-map shortcut.

Faction classification uses the local Forever **1.60.1.70959** `FactionTemplate` client table (FileDataID 1361579), extracted read-only from the existing workspace CASC snapshot and converted with DBC2CSV. Client tables are Blizzard game data. The build input is `tools/data/factiontemplate-70959.csv`.

- Original DB2 SHA-256: `41122e9c640d08a29bc39904d659fabbf3103287eb2bc5378b4e7705f4c4ecc4`.
- CSV SHA-256: `963a24a4a32acd76dea04ac337e037f45d72e2c6a403e3826dfcfc95e28b746d`.
- Snapshot inn access includes 19 Alliance, 20 Horde and 7 shared. With community inns the totals are 22 Alliance, 23 Horde and 10 shared.
- Mailbox access: 26 Alliance, 21 Horde, 62 shared.
- Unclassified access records: 0.

A regression check projects Innkeeper Trelayne through the local Forever Duskwood map bounds: **73.87, 44.41**. This agrees with the approximately 73.9, 44.4 position in the supplied in-game screenshot.

## Scope and updates

This is a public server-project snapshot, **not an authoritative export of the live Forever realm**. Archive integrity, schema, service types, faction classification and sample map projection have been checked; every spawn has not been visited in the client. The snapshot can omit new content or contain stale locations. Runtime discoveries supplement it and are retained across addon updates. Nearby same-category service pins are deduplicated.

Reproduce from the workspace root:

```powershell
python Mapperly/tools/build_services.py
```

The script verifies the pinned archive hash before reading it and uses `tar` for 7z extraction. It needs no SQL server, game writes or Questie installation. It emits a plain Lua dataset and a detailed local extraction report under `assets/services-source`. Release ZIPs include the small dataset, license, generator and faction input; the large source archive and SQL caches are excluded.
