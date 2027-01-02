# Mapperly

## Optional HD maps

Mapperly works on its own with standard maps. Install the separate **Mapperly HD Maps** addon for HD artwork in 49 zones and cities. Switch instantly with the map footer button or **Use HD maps** in Display settings. Your choice is remembered. The optional pack can be removed independently.

![Mapperly logo](Media/Logo.png)

A cleaner world map for **WoW Forever**. Compact and enlarged views, painted location markers, custom notes and coordinate navigation, styled to fit the original game.

**Version: 1.2.24** | **Interface: 16001**

[Download the latest release](https://github.com/Red463/Mapperly/releases/latest) | [Report an issue](https://github.com/Red463/Mapperly/issues)

## Personal NPC locations

Recording starts enabled. In **Settings > Display > My Location**, use **Record NPC locations** to pause recording and the use of personal NPC corrections. Saved sightings stay on your computer in MapperlyDB. No uploads or external addon are required.

Use `/mapperly npcs` to see the saved count, `/mapperly npcs 352` to see a specific NPC's coordinates, or `/mapperly npcs on` and `/mapperly npcs off` to change the setting.

When you open an NPC interaction outside combat on a supported map, Mapperly records the NPC's position when available. Otherwise it saves your interaction point as an approximation. Each faction uses its own sightings. A nearby sighting can update the closest matching service, quest pickup or turn-in within 200 yards. Roaming NPCs may move again. Flight paths, landing points and quest objective areas stay unchanged. The history holds up to eight locations per NPC and 4,096 total.

Version 1.2.24 warns when Polestar covers HD map artwork and helps you rejoin a walking route after a detour. See the [changelog](CHANGELOG.md) for the full release notes.

Mapperly shows 84 bundled spirit healer locations on zone maps by default. Use the map toolbar’s **Filters** button to toggle **Spirit healers**. Version 1.2.10 restores the row label and keeps the full filter list visible. See the [changelog](CHANGELOG.md).

## Installation

1. Download **Mapperly-1.2.24.zip** from the release page.
2. Extract `Mapperly`, `Mapperly_Mesh_East`, `Mapperly_Mesh_West` and `Mapperly_Mesh_Islands` side by side into your WoW Forever `Interface/AddOns` directory.
3. Restart WoW so it discovers the new folders. Keep the three Mapperly 3D packs enabled for on-demand loading.
4. Open the world map with **M**.

Use the release ZIP for installation. GitHub's automatic source archives include development files and use a different outer folder name. Existing Mapperly preferences and notes are preserved when updating.

**Controller UI** uses the game's world map binding to open and close the map. You can also use Back to close it. Mapperly markers stay visible and respond to the mouse. The controller cursor skips these markers. Switching to the mouse and keyboard UI restores normal map controls.

## Smart journey navigation

Mapperly **1.2.0** adds terrain-estimated walking routes within and between supported zones, using bundled Gatherly terrain data without requiring Gatherly. It includes background planning, a map route, distance/time preview, bend-following guidance and Pause/Resume/Skip/Replan controls. Settings now has a **Navigation** tab with **Smart routing** enabled by default and separate world-map/minimap route toggles. Turning Smart routing off immediately converts the current destination to straight-line guidance. Both modes draw their route on the map and minimap; minimap lines follow movement, zoom and rotation.

Open Destinations from the arrow toolbar button, enter coordinates and choose **Preview route** or **Start**. **Active journey** opens the guidance controls. Alt-right-click and `/way` use the chosen route mode. Previews follow the chosen routing mode; changing modes closes a stale preview. A planning panel appears above the map immediately for manual requests, including Alt-right-click. It shows the current stage, elapsed time and search activity. It also shows the number of eligible recorded flight offers and explains when none are available. Cancel stops that calculation while keeping your existing navigation; failures remain readable until dismissed.

Mapperly ships validated walking connections between fixed travel points in 48 zones and retains a bounded session cache across zone changes. Prepared paths match the chosen road mode and current terrain data; arbitrary player/destination approaches and missing pairs still use live terrain searches. Flight unlocks, faction and fares remain character-specific runtime checks.

The journey preview lists walking and supported transport legs. Boats, zeppelins, airships, the verified Great Lift, bundled Deeprun Tram and this character's recorded flight offerings can form part of a journey. Right-click the flight master on your active route to take the planned flight automatically. Hold Shift to choose manually. Board other transports yourself. The tram needs no player trip recording: walk through the source city portal, ride and exit the destination portal, then continue walking. City access uses normal walking paths where available and a labeled portal bearing across indoor mask gaps. Ironforge also uses labeled city-direction guidance for normal destinations when indoor terrain data cannot provide a path.

Open **Destinations > Quests** to search your active quest log by name or ID. Choose **Locations**, then **Preview** or **Go** beside a known objective, turn-in or travel waypoint. **Game** identifies live native quest data; **Snapshot** identifies the bundled Forever database, which may be incomplete or outdated. Some completed sub-objectives cannot be identified individually and are labeled accordingly. Quests without verified locations explain why no destination is offered. Searching does not change quest selection, map view or current navigation. Questie is not required.

Open the **coin purse** on the map and expand **Gear repairs** to find a repairer. NPCs are listed by distance from your character. Click a name to start navigation.

You can also right-click a quest in the native log and choose **Navigate to**. One known location routes directly; several locations appear in a submenu. With no verified location, the action is disabled and its tooltip explains why.

If an exact quest point is blocked, smart routing can stop at permitted ground within 30 yards. The route is labeled **approach**, with final access left to you. The list retains the exact quest coordinates; direct guidance uses those exact coordinates. Without a bounded walkable approach, the existing route is preserved.

Choose **Find quests** in that tab to search quests you have not accepted by English name or ID. Results distinguish **Possible pickup**, **Unavailable**, and **Availability unconfirmed**, using known snapshot requirements and this character's live status. Choose **Locations** to see recorded starters. Known restrictions disable pickup routing; unconfirmed results can navigate to a recorded starter with a clear reminder to check requirements in-game. The catalogue includes unused or inaccessible snapshot content, and many quests have no verified starter. It does not guarantee live availability or infer item drops. Already active quests remain in **Active**.

**3D walking** covers all 55 local navigation maps, including the six capitals. Extract `Mapperly`, `Mapperly_Mesh_East`, `Mapperly_Mesh_West` and `Mapperly_Mesh_Islands` side by side in Interface/AddOns. Keep the packs enabled so Smart routing can load each region on demand. Stormwind has its own detailed street data. See [world coverage and build details](Data/WorldMesh-SOURCES.md) and [Stormwind coverage](Data/CityMesh-SOURCES.md).

The arrow checks for connected floors at turns, stairs, doorways and bridges. The planner can stop up to four yards from a pin behind a counter. Without altitude a pin on overlapping floors can be ambiguous. Cross-zone trips and approaches to transports use the same engine where possible. Existing terrain and access guidance remain available for uncovered areas or missing packs.

If a pin is outside mapped walking terrain, Smart routing looks for reachable ground within **300 yards**. Follow the solid route to that point. The arrow then switches to **Final approach** and points straight to the original pin. This dashed section on the map and minimap ignores terrain, so you may need to go around obstacles. The preview includes both legs.

When your starting point is blocked or Mapperly can't find a suitable approach, it offers **Use straight line** if direct guidance is available. This applies only to the current trip. **Cancel** keeps your current route. When previewing, **Preview line** shows the straight line without starting navigation.

Once following a route, stepping into a restricted player cell keeps the arrow, route and current waypoint active. Swimming is allowed by default. Enable **Avoid swimming** in Navigation > Routing to try a dry itinerary first and retry with swimming permitted if none is found. Unknown liquid coverage and unmodeled bridges may require that retry. These masks do not guarantee collision-free travel through buildings, bridges, caves or fences. Coverage and remaining live checks are on the [implementation checklist](docs/navigation-checklist.md).

The ivory pointer rotates inside a fixed compass rim. The large distance is to your next turn. A smaller line shows route progress or transport instructions and disappears on the final straight. Hover for coordinates, drag the arrow to move it, left-click to edit or right-click to stop. Rejoining safely farther along advances guidance after sustained proximity. A sustained detour triggers a throttled background replan, keeping your destination and previous route until a replacement succeeds. Pausing or switching to direct guidance disables this recovery.

Enable **Settings > Navigation > Routing > Prefer roads** to favor known roads during smart routing. Adjust **Strength** from Light to Strong to choose how readily routing accepts a longer road detour. Balanced retains the original preference. Both choices are saved; changing them replans your current smart destination. Strength is a preference, not a roads-only restriction or a guaranteed maximum detour. Missing road data uses normal terrain routing. Native road textures are hints: small dirt paths may be missing, and town paving may count as road.

Road hints also include native Stormwind street paving and verified static dock floors at seven covered zone maps. Stormwind's boat handoff follows a certified pier corridor; its middle-harbour ground link still takes a detour. Other dock hints are preferences rather than full harbour access guarantees. See [road supplement coverage](Data/RoadsSupplement-SOURCES.md) and [harbour access limits](Data/HarbourAccess-SOURCES.md).

Cross-zone walking currently uses **121 links across 68 zone pairs**, including dry native boundaries without road textures and native-floor-supported Dun Morogh gate, Talondeep, Blackrock and all three Timbermaw branch passages. Ironforge's main entrance and Undercity's static sewer connect to proven interior floor anchors. Exact ground-region labels avoid wasting search work on disconnected terrain islands. Duskwood to Dun Morogh and Bloodvenom Post/Astranaar to Everlook have automated full-route regressions. Whole-city indoor corridors, unsupported transport transitions and unknown custom areas remain outside complete coverage; see the [walking coverage audit](docs/walking-coverage.md). Live testing is still required.

## Features

- **Welcome and update notes:** a brief introduction on first launch and concise changes after updates, shown once across your characters.

- **Two remembered map sizes:** a substantial compact view and an enlarged view with game space around the edges. Drag the title bar in either view to move it; each view remembers its own position. Use Lock to keep it in place. Theme and settings changes preserve placement, and screen bounds include the crest and frame trim.
- **Location markers:** inns, mailboxes, dungeon and raid entrances, flight masters, boats/zeppelins, zone exits and custom notes. Zone maps show [documented passages](Data/ZoneExits-SOURCES.md) alongside links supplied by the game. Click an exit to open the destination map.
- **Simple layer controls:** toggle individual categories in Filters. In Settings, choose which also appear on continent/world maps. Dungeons and raids are enabled there by default. The other layers default to zone maps.
- **Appearance themes.** Open **Settings > Display > General** to choose **Default**, **Minimal Charcoal**, or **Modern**. Modern gives Mapperly’s controls flat charcoal panels, gold selection marks and rounded switches. When entering or leaving Modern, type `/reload` when ready. Switching between the two older themes still takes effect immediately. Your existing choice is preserved, and all three work without Gatherly.
- **Map side panel:** Destinations, Notes, Filters and Settings open beside the map, in the same place as the quest log and nearby services. Click a tool again to close it and restore your quest-log view. Every toolbar panel uses the Nearby Services width. The compact layout keeps actions in view, and longer lists scroll within their panel.
- **Optional quest pane:** the quest icon opens or closes the native quest list and remembers your choice.
- **Useful map details:** player/cursor coordinates, recommended zone levels when reliable data is available, optional unexplored-area reveal and a repeatable player-location ping.
- **Navigation and destinations:** enter coordinates or Alt-right-click a map location/marker for an immediate waypoint. Follow a movable direction/distance arrow; save named favourites and revisit the latest 20 unique destinations.
- **Custom notes:** choose from twelve purpose-made symbols (enemy, chest/loot, POI, scenic spot, building, danger, camp, meeting point, resources, fishing, cave and travel); edit names, descriptions, groups and painted icons in a window matching Settings. Browse and search notes across all zones.

## Map controls

Use the standard Blizzard close button at the top right of the header to close the map. Hover any icon in the right-hand toolbar for its description. From top to bottom:

| Control | Action |
| --- | --- |
| Resize arrows | Switch compact/enlarged view. Arrows indicate the next action. |
| Parent map | Zoom out to the parent zone, continent or world map. |
| My location | Return to your current zone and ping the player arrow. |
| Navigate | Open Coords, Saved, Recent and Quests. Alt-right-click the map or a marker for a quick waypoint. |
| Add note | Open the note editor at your character. Alt-click the map to place one elsewhere. The My notes tab browses existing notes. |
| Filters | Toggle Mapperly location categories. |
| Quest symbol | Show or hide the quest log. |
| Coin purse | Browse services within 2,000 yards of your character. Expand Vendors to see what they sell, Gear repairs to find a repairer, or Trainers to find a specialty. Search by item, service or NPC name. Each row shows the straight-line distance to the listed provider. Click it to navigate. |
| Reveal | Show unexplored map artwork. This does not grant exploration credit. |
| Lock | Lock or unlock the map position. |
| Settings | Open Mapperly's options beside the map. |

The coin-purse drawer remembers which sections you collapse. A goods row shows the closest matching merchant, an item they sell and their distance in yards. The small **+** beside a row lists other nearby providers. The catalogue describes recorded stock, so a limited-supply item can be sold out when you arrive.

Click a custom note to edit its name, description, group or icon. Notes stay in the Custom notes layer regardless of their chosen icon. The My notes tab searches names, groups, descriptions and zones. Right-click a custom note to remove it. Shift-click inserts its name and coordinates into an active chat edit box; nothing is sent automatically.

### Navigation

**Alt-right-click** any map position or marker to start navigation immediately. Mapperly and standard native pins use the exact marker position; raw addon buttons inside native/HBD wrappers are also supported. Markers that entirely bypass these map systems may need an Alt-right-click beside the icon. Ordinary marker clicks and Alt-click note placement keep their existing actions. Dragging does not place a waypoint.

Use **Save** in Coords to keep a named favourite without starting navigation. **Saved** offers Edit, Go and Remove; **Recent** keeps the last 20 unique successful destinations and offers Edit, Go, Save and Clear history. Saved and recent records survive reloads. Visiting the same point moves it to the top of history.

Open the destination map, click Navigate, enter X and Y from **0 to 100** (decimals supported), then press **Start**. Close the map to follow the arrow. Drag the arrow to move it, left-click it to edit, or right-click it to stop. Right-clicking the destination pin or using Stop in the entry window also cancels navigation. Arrival within ten yards clears the destination.

With **Smart routing** enabled, the guide follows the planned walking and supported transport legs. Turn it off for a straight-line bearing. If position/facing is unavailable, guidance waits. The arrow position is remembered; validated destinations can be resumed after reload through the resume offer. Saved and Recent destinations remain available. Gatherly is not required and its navigation is not changed.

### Commands

- `/mapperly` opens the map or its filter menu. In the controller UI, open the map with your world map binding first.
- `/mapperly help` lists commands.
- `/way 10.23 52.65` starts navigation when no other addon owns `/way`. Add an optional name after the coordinates.
- `/mapperly way 10.23 52.65` always starts Mapperly navigation, including when another addon handles `/way`.
- `/mapperly note 1431 25 50 Meeting point` adds a permanent custom note.
- `/mapperly pin portal 1453 50 50 Destination name` adds a manually verified location.
- `/mapperly resume` opens the saved-journey resume offer.
- `/mapperly report` opens copyable route diagnostics.
- `/mapperly debug` prints build/map/pin diagnostics for bug reports.
- `/mapperly mapreport` opens a copyable map-position report. To capture a reset, use `/mapperly mapreport start`, reproduce it, then `/mapperly mapreport`. Capture is opt-in and lasts only for this session; `/mapperly mapreport stop` stops it without opening the report.

Waypoint commands use the viewed map while it is open, otherwise your character's current zone. Coordinates are percentages from 0 to 100. Invalid input leaves the current destination unchanged. Mapperly respects existing and late-loaded `/way` handlers; it does not run a second navigation arrow alongside them.

## Coverage and compatibility

Mapperly includes **55 inns and 109 mailboxes**. Nine inns supplement the public Forever server snapshot with approximate community locations in Azshara, Mount Hyjal, Riverglades and Shen'dralas. Interacting with services records additional discoveries and merges nearby duplicates. Mapperly does not read Questie/QuestieDB. See [service data provenance](Data/Services-SOURCES.md).

The flight layer covers **35 regular Alliance stops and 34 regular Horde stops**. Both factions see Ratchet, Marshal's Refuge, Summit of Eternity and Tainted Foothills. Druids also see their Nighthaven flight. A visible marker does not unlock a journey.

**Raid entrances** use a red horned portal for Onyxia’s Lair, Hyjal Summit and both outdoor entrances to The Barrow Deeps. Blue portals mark dungeons, including Lower and Upper Blackrock Spire. The raid layer starts with your existing dungeon preferences. Change it independently in **Filters** or **Settings → Layers**.

Dungeon, flight and transport metadata is bundled from OpenMap. Recommended zone levels use valid client data first, then a cited recommendation table. They are guidance ranges, not quest or entry restrictions. Some zones have no client map links. Reveal metadata may not cover every area.

**Portals are manual locations only:** no verified portal-location dataset is bundled. Enabling the layer does not create portal pins automatically.

The map keeps native pin providers so Questie, Gatherly, RareScanner and other map addons can continue drawing their own markers. Mapperly filters affect its own pins. Other addons that resize or replace the map can conflict. Compatibility depends on the addon mix; please include it with bug reports.

Mapperly checks for two map conflicts when you open the map. Each warning appears once per session and waits until combat ends and other Mapperly dialogs close. Mapperly leaves both addons' settings unchanged.

- **Polestar** can cover HD artwork with standard textures in unexplored areas. Open `/polestar options` > Map > Rares, travel & zones > Zones and coordinates and set **Unexplored areas** to **Hidden**. You can leave Mapperly’s map reveal enabled. Both Polestar reveal modes trigger the warning unless Lite mode is active.
- **EnhanceQoL** can reset the map position. Open `/eqol` > Interface > Mover > World, untick **World Map**, then `/reload`. Other mover features can remain enabled.

Scheduled journeys now include **25 directed boat, zeppelin and airship links across 12 services**, with faction-appropriate choices in Navigation settings. Follow the walking route to the land approach, board manually and follow the travel/disembarking instructions. Through sailings keep you aboard at intermediate stops. Travel choices changed aboard take effect after landing. Blue map/minimap lines show native sailing pieces; total times include planning assumptions, not live timetables. See [transport sources and limits](Data/Transports-SOURCES.md).

**Interactive travel connections:** enable the desired transport/flight layers and their **On continents** options in Location layers. On world/continent maps, hover a marker to highlight available outgoing connections; click it to choose a destination, then **Preview** or **Navigate**. The chooser uses current method preferences, faction policy, this character's recorded flights and known fare affordability. It plans to the chosen destination using enabled travel methods; it does not force the clicked boat or flight. Previewing a connection never buys a flight. **Settings ? Navigation ? Routing ? Show travel connections** enables an optional background network, **off by default**. It uses smooth schematic curves with a fine blue stroke and dark underlay; return trips are drawn once. These curves show which stops connect, not exact flight or sailing paths. Active journeys and marker-hover previews are independent; continent hover previews retain native geometry where available. Rendering is bounded. The redesigned network is switched off once on upgrade; subsequent choices are remembered.

**The Great Lift** connects the Barrens and Thousand Needles in either direction, with its own default-on Lifts setting. Access and boarding are manual; navigation checks the destination floor or checked clear exit ground before resuming walking. Clear exit areas also support clients that return no usable altitude. Its 120-second planning allowance is an estimate. The bundled Deeprun Tram supports both city directions through its separate Trams setting; other capital lifts are not included. See [local transport coverage](Data/LocalTransports-SOURCES.md).

**Discovered flights** are enabled in Navigation settings. Open flight masters to record this character's offered routes and quoted fares; only those directed itineraries can be planned. When the next step is a flight, right-click the matching flight master to pay the fare and fly. Hold **Shift** as the flight map opens to choose manually. To keep choosing manually, turn off **Settings → Navigation → Travel → Automatically take planned flights**. This setting is on by default. Mapperly leaves the choice to you if the offer is unclear, the fare exceeds the planned amount or it cannot verify that you can afford the flight. The navigation arrow waits while flying, resumes on a verified landing and can update after an early landing. Journey previews show historical quoted/estimated fares and flight totals. Native geometry covers 65 masters/286 directed segments; Freewind Post currently supports proven boarding outward but has no verified arrival handoff. Platform/building access is manual. See [flight sources and limits](Data/Flights-SOURCES.md).

**On-screen route steps** show up to ten journey legs while playing, with completed steps muted and the current step highlighted. Longer journeys keep the current step inside the visible ten-step window. Drag the panel to move it; minus shows only the current step and plus restores the full list. Closing the panel keeps navigation running. Restore it with **Settings â†’ Navigation â†’ On-screen route steps**. Its position, visibility and collapsed state are saved, and it hides automatically when navigation ends. A turquoise line with a deep blue-green edge leads to a compass pin. Gold arrows show the direction of travel, with a single cue on the minimap. The line is 5 px on the world map and 3.5 px on the minimap. The travelled part fades to a thinner trail, dashed on the minimap. Blue dots mark transport legs. Choose **Navigation → Route style** to change the width, colours or optional direction markers.

Boat legs include dashed port-to-port links across the ocean on the Azeroth overview. These are schematic travel connections, rather than exact sailing paths through loading transitions. Hover a visible boat marker on a world/continent overview to preview its outgoing service without changing navigation. Enable boat markers on overview maps through the location-layer settings; the existing visibility preference is preserved.

Zone maps and continent-map zone hovers show **minimum and recommended fishing skill** beneath the quest-level heading where published reference data is available. Hover the fishing line for its source, lure-bonus explanation and special-water exceptions. These values are reference guidance rather than verified live server requirements; unsupported zones stay blank. The data is bundled and does not require a fishing addon. See [fishing reference coverage](Data/FishingLevels-SOURCES.md).

## Development

Python development dependencies are separate from the addon and are not needed in game.

```sh
python -m pip install -r requirements-dev.txt
python tests/run.py
python tests/gamepad_map.py
python tests/map_pin_refresh.py
python tests/marker_coverage.py
python tests/raid_entrances.py
python tests/spirit_healers_builder.py
python tests/spirit_healers_map.py
python tests/combat_map_open.py
python tests/taint_diagnostics.py
python tests/navigation.py
python tests/themes.py
python tests/modern_theme.py
python tests/modern_map.py
python tests/zone_exit_pins.py
python tools/audit_zone_exit_markers.py
python tests/destinations.py
python tests/destination_ui.py
python tests/map_interactions.py
python tests/map_position.py
python tests/way_command.py
python tests/journey.py
python tests/city_mesh.py
python tests/world_mesh.py
python tests/world_mesh_data.py
python tests/journey_navigation.py
python tests/overview_navigation.py
python tests/feathermoon_navigation.py
python tests/auto_flights.py
python tests/journey_ui.py
python tests/minimap_route.py
python tests/services_builder.py
python tools/package.py
```

The package script reads the version from `Mapperly.toc` and writes an installable ZIP to `dist/`. It excludes Git metadata, dependencies, test files, generated-source artwork and database downloads. Source art and image-generation prompts are in `assets/`; large service-database downloads are cached locally and ignored by Git.

The tests use a bundled native-frame double and Lua 5.1 runtime. They cover syntax, saved preferences, map fitting, pin visibility and interactions, settings, opacity, navigation geometry/state and texture encoding. They do not replace in-game rendering and compatibility checks.

## License and credits

**Mapperly's original code and artwork are MIT licensed.** See [LICENSE](LICENSE).

Bundled third-party components retain their own licenses, including BSD-licensed HereBeDragons, MIT OpenMap metadata and GPL-2.0 service-location data. These components are not relicensed under MIT. See [NOTICE.md](NOTICE.md), [Data/SOURCES.md](Data/SOURCES.md) and the license files in `Libs/`.

[Changelog](CHANGELOG.md)
