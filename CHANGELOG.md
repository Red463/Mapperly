# Changelog

## 1.2.24 - 2027-01-02

- Mapperly warns once per session when Polestar's map reveal can cover HD artwork. To keep HD maps visible, open /polestar options and set Unexplored areas to Hidden.
- After a detour on foot, the world map, minimap and navigation arrow can guide you to a reachable turn ahead on your route.
- Mapperly checks nearby turns as you move, so short detours can avoid a full route calculation.

## 1.2.23 - 2026-12-27

- Smart routing now uses 3D walking paths across 55 supported local maps, including all six capitals. Routes can follow streets, stairs, bridges and doorways.
- Walking legs can use 3D paths to reach zone crossings and transport stops. Stormwind and Orgrimmar now favour the road through the city gates.
- Quest and service routes can guide you to a nearby floor when a counter or other obstacle blocks the exact pin.
- Both maps now show turquoise routes, gold arrows and matching destination pins. Adjust line colours, width and direction markers under Navigation > Display > Route style.
- The new compass arrow shows the distance to your next turn. Hover for coordinates. On the final straight, the distance appears only once.
- Install all four folders from the ZIP and restart WoW. The three regional packs load on demand. Existing terrain guidance remains available where 3D paths are unavailable.

## 1.2.22 - 2026-12-26

- Fixed a flicker when another fade changed the world map's opacity between updates, even with both opacity sliders at 100%.
- Route planning and previews now use the destination zone when you select a waypoint on the Azeroth or continent map.
- If the game can't identify the zone, Mapperly asks you to zoom in and keeps your current route.

## 1.2.21 - 2026-12-25

- Smart routing can guide you to reachable ground within 300 yards of a blocked pin, then switch to a straight-line final approach. Both maps show the last stretch with dashes.
- If no suitable approach is available, you can choose straight-line guidance for one trip. Cancel keeps your current route.
- Shared dungeon markers now list each wing on its own row with the level range alongside it.
- Mapperly remembers NPC locations when you interact with them. Nearby services and quest pickups and turn-ins can use those personal sightings.
- Recording is on by default. Turn it off under Display > My Location. Use /mapperly npcs to check recording status.
- Planned flights can depart automatically when you open the flight map. Hold Shift to choose manually.
- Removed the unconfirmed Jessica Chambers inn and vendor at Light's Hope Chapel.

## 1.2.20 - 2026-12-19

- Zone and continent maps now show raid icons only for Onyxia's Lair, Hyjal Summit and The Barrow Deeps. Both outdoor entrances to The Barrow Deeps remain visible.
- Blackrock Mountain keeps its dungeon marker for Lower and Upper Blackrock Spire. Dungeon searches now exclude raids, including those that share an entrance with a dungeon.

## 1.2.19 - 2026-12-18

- Fixed overlapping icons for inns, mailboxes and flight masters when you interact a few steps from the bundled location. Existing discoveries merge automatically on the map.
- Revisiting a service from a slightly different spot now reuses the saved discovery. You can keep your saved data and manual pins.

## 1.2.18 - 2026-12-14

- Both factions can now see flight masters at Ratchet, Marshal's Refuge, Summit of Eternity and Tainted Foothills. Nighthaven's special flights appear only for druids.
- Red portals mark raid entrances, including Hyjal Summit and both outdoor entrances to the Barrow Deeps. Blue portals mark dungeons.
- Toggle Raid entrances in Filters or Settings → Layers. It starts with your dungeon preferences. At Blackrock Mountain, the two icons share a waypoint.
- Find nine more inns across Azshara, Mount Hyjal, Riverglades and Shen'dralas, plus another spirit healer on Zephras Isle.

## 1.2.17 - 2026-12-14

- Opening the map loads Mapperly markers once. Resizing and zooming keep existing markers and flight badges without repeating flight scans.
- In the controller UI, use the game's world map binding to open and close the map. Back also closes it. Mapperly markers respond to the mouse and the controller cursor skips them.
- Mapperly queues your latest map change during combat and applies it afterward. Closing the map or selecting another zone cancels the request.

## 1.2.16 - 2026-12-07

- Zone exits now mark 123 documented approaches across 49 maps. Hillsbrad shows five, including separate paths to Alterac via the northern road and Ravenholdt Manor.
- Look for the painted gold signpost in the sidebar and on the map. Its dark outline keeps it visible against parchment.
- Quest turn-ins and level-ups refresh the Quests drawer when it is visible. Mapperly waits until the map is open before changing the native quest pane.

## 1.2.15 - 2026-12-04

- Download Mapperly HD Maps 1.0.0 separately for enhanced artwork in 49 zones and cities. Standard maps are included with Mapperly.
- Switch map artwork from the footer or Display settings without losing zoom, pan or exploration. Your selection is remembered.
- Without the optional pack, hover the grey HD button to see how to enable it. The HD pack requires Mapperly.

## 1.2.14 - 2026-12-04

- Choose Modern in Settings > Display > General for flat charcoal panels, gold selections and rounded switches. Your existing theme stays selected until you change it.
- Entering or leaving Modern takes effect when you next reload the UI. Default and Minimal Charcoal still switch immediately between each other.
- Modern includes the main map window, with a charcoal title bar, thin border and a small Mapperly badge. The updated badge also appears in the add-on list and dialogs.
- Zone maps now show exits from the bundled walking-route data. Location filters show the exit count and identify manually added portal markers.
- Zone exits use a bright gate-and-arrow marker. Overlapping road and bridge records share one marker at five crossings, including Duskwood–Westfall. Routing is unchanged.
- Nearby Services uses a gold arrow for expandable sections and alternate locations. It points right when closed and down when open.
- Navigation’s Travel settings now explain which methods Mapperly can include in a route and how to exclude one.

## 1.2.13 - 2026-12-02

- If you choose a new destination during a taxi ride and switch to direct guidance, the arrow now keeps pointing to that destination after you land.
- Walking routes have been refreshed in seven zones. All 3,544 cached paths and both Great Lift handoffs were rechecked against the bundled Forever routing data.
- Press M to open the world map during combat. If you use /mapperly while the map is closed, it opens after combat ends.
- All nine location filters and both footer buttons now fit the compact map drawer without extra scrolling at the standard quest-pane width.

## 1.2.12 - 2026-12-02

- The world-map header now uses Mapperly’s new map-and-compass emblem.
- Look for the gold M badge in the WoW add-on list and in standalone Mapperly windows.
- The project README now shows the full Mapperly wordmark.

## 1.2.11 - 2026-12-02

- Click My Location to highlight your player arrow with three expanding cyan rings. The rings follow your character and stay the same size on screen as you zoom.
- In Settings → Display → My Location, choose a ring colour, set each pulse to 0.3–2.0 seconds, and choose 1–6 pulses. Reset defaults restores cyan and three 0.8-second pulses.

## 1.2.10 - 2026-11-30

- The map toolbar’s Location filters now labels the Spirit healers row. The Show all and Hide all buttons sit below the list so Custom notes stays visible.
- The Riverglades map now shows that its fishing skill requirements are unconfirmed.

## 1.2.9 - 2026-11-30

- Find 83 bundled spirit healer locations on the world map, including two in Riverglades. Look for the new winged spirit icon and hover for coordinates.
- Spirit healers appear on zone maps by default. Use **Filters → Layers → Spirit healers** to hide them or show them on continent maps.

## 1.2.8 - 2026-11-26

- Walking routes to and from Farholde Keep in Riverglades now use the bridge over the river, including when swimming is disabled.
- Hover a flight master on the continent or world map to preview direct paths before recording departures there. Click to choose from your eligible, recorded flights.
- Fixed an Escape-key conflict that could show a Blizzard blocked-action warning while the map was closed. Escape still closes the map when opened during combat.

## 1.2.7 - 2026-11-26

### Navigation and ferries

- Long cross-continent trips, including Stormwind to Desolace, prioritise walking connections that advance the whole journey, cutting down on unnecessary searches.
- If a same-zone pin falls outside mapped walking terrain, smart routing automatically looks for connected ground within 80 yards. It shows how far the route ends from your pin.
- At Booty Bay, follow the arrow to the Ratchet ferry plank at 26.0, 73.2. Arriving by a different boardwalk also switches guidance from walking to boarding.
- The route-planning popup counts down before closing. Completed routes stay visible for five seconds and cancelled calculations for three. Errors stay open so you can copy a report.

### Flight masters and map controls

- Flight-master pins show a green check for confirmed stops, a padlock for stops the game marks undiscovered, and a plain boot when status is uncertain. Hover for details.
- Opening a flight map confirms the current stop and reachable destinations for that character, avoiding false green checks on unlearned stops.
- Escape now closes the world map during combat. Press Escape again to open the game menu.

### City routing coverage

- Audited roads, bridges and tunnels in six capitals and improved bridge-floor detection tools. The audit documents remaining gaps in Stormwind, Ironforge and other cities.

## 1.2.6 - 2026-11-26

### Nearby services and map tools

- Open the coin purse on the map to find nearby repairers, vendors, trainers, innkeepers, flight masters and mailboxes. Check the distance and click a result to navigate.
- Expand a category to browse goods by icon, see who sells an item or find another provider. Search by item, service or NPC name. Vendor and trainer locations come with Mapperly.
- Destinations, Notes, Filters and Settings now open beside the map at the same width as Nearby Services and the quest log. Switch tools without resizing the map canvas.
- Preview a route beside the map and go back to its destination. Notes shows all twelve symbols together, Settings uses shorter pages, and long lists expand with the map.

### Faster, more reliable journeys

- Long routes use precomputed walking connections and check walking and transport options earlier. The planner skips disconnected ground and avoids repeating failed searches.
- Cross more bridges within and between zones, including the Southfury bridge, the Westfall to Duskwood bridge and the northern Stranglethorn road to Duskwood.
- Verified bridge decks now guide you through narrow or tilted crossings. Mapperly checks both approaches, avoids unproven shortcuts and handles journeys starting on a deck.
- Walk through all four Dun Algaz tunnels between Loch Modan and the Wetlands. The arrow follows the tunnel to its far exit even when the zone changes underground.
- If planning fails, choose Copy report and press Ctrl+C (Cmd+C on Mac) to share the attempt in Mapperly's CurseForge comments. Reports include the destination, settings and timings.

### Route appearance and fishing

- Follow a continuous world-map line with rounded bends and a consistent width as you zoom. Completed sections fade, transport legs use blue dots and the minimap shows one cue ahead.
- In Settings > Navigation > Display > Route style, change the colours ahead and behind you, line width and direction markers on both maps. A live preview shows your choices.
- Hover a zone or city on the continent map to see its minimum and recommended fishing skill where known. Larger text and a shorter tooltip make the guidance easier to read.

## 1.2.4 - 2026-11-24

- Redraw optional world/continent background travel connections as clean schematic curves with a fine blue stroke and dark underlay. Deduplicate return trips, keep native projection gaps separate and cap complete curves in a reused pool. Active journey geometry and marker-hover previews remain independent.
- Rename the setting to Show travel connections in Navigation > Routing, add an explanatory tooltip and default it off. Switch the former default-on layer off once on upgrade; retain all subsequent explicit choices without replanning or changing travel-method settings.

- Show both minimum and recommended fishing skill below the map's quest-level heading using bundled published reference values for 43 original zones/capitals. Show ranges for Stranglethorn, Feralas and Azshara special waters. Preserve the reference-data caveat on hover and omit unsupported/overview maps without guessing.
- Keep fishing text readable in both themes, preserve map click-through and reserve a separate native subzone-label row when fishing levels are shown. No fishing addon, tracking changes, aura queries or live server lookup is required.

- Defer Mapperly pins' native mouse-passthrough setup during combat, coalescing repeated updates and restoring the latest routing after combat. Discard released or hidden pins without changing shared Blizzard mixins. Add a combat-restricted acquisition regression.
- Add an opt-in taint diagnostic package with passive blocked-action stacks, existing native error stacks and selected taint owners. The separate aura warning still needs in-game confirmation; see docs/taint-investigation.md.

- Redesign What's new with a prominent version heading, inset check-marked highlight rows, a subtle footer divider and content-sized height. Replace the fixed, vertically centered text block with larger top-aligned, wrapped release text.
- Measure each row and keep footer/action spacing consistent for one to four highlights, reusing native Mapperly panels and the red Got it button in both themes. Top-align the welcome overview as well.
- Preserve account-wide once-per-version tracking, existing close/Escape behavior, combat/modal deferral and announcement data format. Extend announcement tests for compact short updates, wrapped highlight rows and footer/button fit.

## 1.2.3 - 2026-11-23

- Restore and verify the native movable flag before starting an unlocked map drag. Native display/first-show changes can clear it independently of Mapperly's saved lock option.
- Guard rejected movement attempts, stop any partial move, clear the dragging guard and drain deferred layout work without saving a failed drag. Record failures in active map diagnostic captures.
- Retain lock and protected-frame combat checks. Extend the native frame test double to model movable state; reproduce the reported StartMoving error and cover both sizes/themes in/out of combat, forced refusal and failed-start cleanup.

## 1.2.2 - 2026-11-23

- Fix opening the map from closed during combat through M and `/mapperly`. Show the normal unprotected frame without calling the addon-blocked ShowUIPanel helper; retain the native global game-rule check and out-of-combat opening path.
- Defer the native first-show display-mode transition and restore Mapperly's saved layout after combat, without overwriting size/quest-pane choices, losing position or closing the reopened map.
- Add regressions for combat opening, repeated toggles, first-open initialization, native disabled-map rules, protected-frame guards and the actual combat-end event handler. Keep existing movement/closing behavior.

## 1.2.1 - 2026-11-23

Consolidates all local updates since 1.2.0.

- Replace addon branding with the supplied blue-and-gold icons, M portrait badge and full wordmark. Preserve transparency, supplied native-size pixels and existing portrait fitting; retain crest-free compact route panels.
- Allow unlocked, unprotected map dragging and immediate X/M closing during combat. Finish native panel-manager cleanup after combat without closing a reopened map; retain lock, resizing and protected-frame restrictions.
- Warn once per session when EnhanceQoL's active World Map mover can override Mapperly positioning. Include exact configuration instructions, defer during combat/other dialogs and leave external preferences unchanged.
- Fix diagnostic capture enabling mouse input on decorative trim and blocking title-bar dragging. Retain global mouse-focus/setter tracing, and include trim/title-bar geometry, input state and protected status in reports.
- Include regression coverage for native mouse-hook side effects, read-only conflict detection and combat movement/closing. Reload after installing to clear old diagnostic hooks.

See [release details](docs/release-1.2.1.md).

## 1.2.0 - 2026-11-23

Consolidates all navigation previews, release candidates and subsequent fixes since 1.1.1.

- Add default-on smart terrain routing across supported zones, optional straight-line guidance, road preference with five strengths, and best-effort swimming avoidance.
- Combine walking with eligible discovered flights, boats, zeppelins, airships, bundled Deeprun Tram and native Great Lift guidance. Show transport links and hover previews across continent/world maps.
- Draw world-map and minimap routes with visible direction indicators and faded completed sections. Follow upcoming turns with the navigation arrow and show up to ten route steps; collapse to the current step.
- Add planning progress/cancellation, preview and active-journey controls, safe detour replanning, later-route rejoins and character-specific resumable destinations.
- Search active quest objectives and turn-ins, search the standalone quest catalogue for recorded pickups, add native quest-log Navigate to actions, and find nearby reachable services by walking route.
- Accelerate planning with validated precomputed walking paths, bounded caches, road lookup optimizations and prioritized complete transport itineraries.
- Improve road/dock data, boat walking handoffs, takeoff/landing progression, Great Lift exits, simple tram portal stages and labeled Ironforge city guidance where indoor terrain is unavailable.
- Refine themed settings/navigation panels, classic red buttons, route-step spacing and icons. Fix M not closing the map with some native per-character preferences.
- Add first-launch welcome and once-per-version update windows, shared across characters. Add copyable route reports and opt-in map-position reset diagnostics.
- Retain existing settings, custom notes, saved/recent destinations, themes and addon pin compatibility. Terrain/quest coverage limits and the remaining ultrawide snap-back investigation are documented in the release notes.

See [release details](docs/release-1.2.0.md), [in-game checks](docs/testing-1.2.0.md) and [archived development notes](docs/development-changelog-1.2.0.md).

## 1.1 - 2026-11-22

Release build **1.1.1**. This entry consolidates all changes since 1.0.0, including the initial 1.1 release and subsequent local development builds.

### Navigation and destinations

- Navigate directly to markers or place quick waypoints with **Alt-right-click**, preserving normal marker actions and the game's Ctrl-click ping system.
- Use **`/way X Y [name]`** to start navigation with decimal coordinates. Mapperly claims `/way` only when free and yields to other addons, including late-loaded handlers and cached registrations.
- Use **`/mapperly way X Y [name]`** whenever another addon owns `/way`. Commands use the viewed map while it is open, otherwise your character's current zone. Invalid input preserves the active destination.
- Save named destinations and revisit the latest **20 unique destinations** through Coordinates, Saved and Recent tabs. Favourites and history survive reloads.
- Preserve exact positions for supported Mapperly, native and addon markers; dragging does not place a waypoint.

### Custom notes

- Add and edit note names, descriptions, groups and icons in a dedicated window matching Settings.
- Browse and search notes across zones, navigate to them, share coordinates with Shift-click, or remove them with right-click.
- Choose from **twelve new painted symbols** with transparent, size-matched textures. The picker has no purpose labels, so each symbol can represent whatever the player chooses. Existing notes and older icon choices are preserved.

### Themes and map appearance

- Add the **Default** theme with warm Classic panels, Blizzard-style frames, native tabs and primary actions. Keep the previous look as **Minimal Charcoal** in Settings. Theme choices save immediately and switch without losing open drafts.
- Refine settings, note and destination windows, including button captions and inactive-tab spacing. Reset map position uses the native primary-button treatment, matching the red Blizzard Done button in Default.
- Fit the original Mapperly crest into its circular frame and use a standard Blizzard close button. Show Mapperly and the installed version in the title bar.
- Match the toolbar and footer to the brown header, keep frame borders consistent, and position toolbar controls below the header.
- Centre the zone name and level range in larger white outlined text; place native hover/POI labels on a separate row.
- Move Blizzard's Map Pin control to the upper-right of the map, clear of the crest and left-side addon controls.

### Position, sizing and usability

- Remember **independent compact and enlarged positions**, and allow dragging either unlocked view. Theme, lock and quest-pane changes preserve placement.
- Fit restored positions to the current display with room for the crest and borders, including ultrawide resolutions and UI-scale changes.
- Defer fitting/layout callbacks during dragging, save the released position first, then apply pending updates. Stop repeatedly invoking Blizzard's minimise/reposition routine on ordinary settings changes.
- Extend compact sizing down to **50%**, retaining readable text, marker sizes and native quest-pane width. Fit all toolbar actions on smaller screens.
- Keep player and cursor coordinates together at the left of the footer, separated by a pipe.
- Refresh hovered toolbar tooltips immediately after clicks and state changes.

Updating from 1.0.0 preserves existing settings, notes and preferences. No Gatherly or Questie dependency is added. Existing third-party licenses and notices are retained.

## 1.0.0

First public release for WoW Forever (Interface 16001).

- Remembered compact/enlarged map views, movable compact mode and stable movement opacity.
- Compact painted icon toolbar with dedicated settings, quest log and location controls.
- Standalone inn/mail data, dungeon entrances, flight masters and transport markers.
- Per-layer continent visibility and marker priority over standard gathering nodes.
- Custom notes, zone-level labels, optional unexplored-area reveal and coordinate readouts.
- Live marker-size previews and icon-labelled settings rows.
- Coordinate navigation with a movable direction/distance arrow and painted destination pin.
- Original Mapperly code released under MIT; third-party notices retained.

## Development builds

0.1.30 replaces the navigation destination?s plain map arrow with a hand-painted gold-and-ruby waypoint pin matching the map-marker family. It uses the current marker-size setting and 32/64/128px transparent texture variants. The gameplay HUD arrow and navigation behavior are unchanged. Source artwork and exact built-in image generation prompt are `assets/Destination.png` and `Destination-prompt.json`.

0.1.29 adds standalone coordinate navigation. The gold arrow button beneath My location opens X/Y entry for the viewed map (0?100, decimals supported). Start creates a destination pin and a movable direction/distance HUD that stays active after closing the map. Right-click the arrow or destination pin, or use Stop in the entry window, to cancel. Arrival within ten yards ends navigation automatically. The guide works across adjacent zones on the same world instance, waits when position/direction is unavailable or a different continent/instance is required, and provides a direct bearing rather than a terrain route. HUD position is remembered; destinations are session-only. Gatherly is not required and its route is not changed. See [navigation details](docs/navigation-design.md).

0.1.28 adjusts the dungeon swirl to a middle level of detail: defined painted ribbons, subtle brush texture and brighter edges, without the original dense fine streaks. Source and exact built-in image edit prompt are `assets/Dungeon-balanced.png` and `Dungeon-balanced-prompt.json`.

0.1.27 simplifies the blue dungeon portal swirl to a few broad, softly painted ribbons, reducing fine detail while retaining the stone frame and lighter blue palette. Source art and exact built-in image edit prompt are `assets/Dungeon-simple.png` and `Dungeon-simple-prompt.json`.

0.1.26 lightens the blue dungeon marker toward azure, retaining the doorway artwork. The lighter icon is shared by map pins, location-layer rows and live size previews. Source and exact built-in image edit prompt are `assets/Dungeon-light-blue.png` and `Dungeon-light-blue-prompt.json`.

0.1.25 replaces the dungeon marker with a blue variant of the purple portal artwork. Dungeon markers, location-layer rows and size previews share the new asset. Portal markers retain their original purple art. The source PNG and exact built-in image editing prompt are saved as `assets/Dungeon-blue.png` and `Dungeon-blue-prompt.json`.

0.1.24 refreshes the settings window with a branded charcoal header, highlighted page tabs, grouped display/size/opacity panels, and aligned location-layer rows. Every location name has its matching map-marker icon. The marker-size slider includes live inn, mailbox, dungeon and flight-master samples that use the selected dimensions and the same texture tier as actual map pins. Preview size restores on reopen; settings remain automatic and the window scales to fit smaller screens.

0.1.23 refines the compact icon directly from the expand artwork so its arrows share the same short, chunky proportions, broad heads and painted gold finish. Only the individual arrows? directions change. The source edit and prompt are `assets/toolbar/Compact-v2.png` and `Compact-v2-prompt.json`.

0.1.22 adds a generated inward-arrow icon for the Use compact map action. In compact mode the button shows outward arrows to enlarge; in enlarged mode it shows inward arrows to compact. The icon follows the saved map mode and updates immediately on layout changes. Source artwork and the exact built-in image_gen prompt are saved under `assets/toolbar/Compact.png` and `Compact-prompt.json`.

0.1.21 removes the icon-button borders and expands their solid face to the full 28-unit target. Artwork grows to 24 units with two units of padding; the rail narrows to 32 units. Filters uses a new generated stacked-map/checkmark icon instead of the funnel. The footer now contains separate Player and Cursor columns with explicit padding and width limits, plus clean placeholders when positions are unavailable. Its opaque background draws above legacy coordinate labels underneath it, avoiding competing text in the same strip.

0.1.20 replaces text actions with painted icons in a dedicated right-side rail. Buttons are 28?28 UI units with 20-unit icons, darker solid charcoal faces, complete borders, hover tooltips and active highlights. The rail reserves 36 units outside the map and quest content, preserving the map aspect ratio and native quest width. Nine new transparent icons match the existing marker style; the generated quest symbol is reused with its drawer arrow. The zone name and recommended level range remain in the header. Source art and exact built-in image-generation prompts are in `assets/toolbar`; `tools/build_toolbar.py` produces 128/64/32px RGBA TGA variants.

0.1.19 adds per-category **On continents** checkboxes under **Settings ? Location layers**. Dungeons are enabled on overview maps by default; every other category defaults to zone maps only. Overview includes continent, world and cosmic maps. The main Show/filter checkbox remains the master switch. Existing main filters and notes are preserved. Zone markers use the native layer immediately above AREA_POI resource nodes, below active quests and player/group arrows. Buttons now draw explicit pixel-snapped foreground borders, including the zone heading?s right edge.

0.1.18 keeps the native quest-list background fitted to the full list height. It restores the atlas coordinates after Blizzard?s fixed-height resize/crop and refits after quest updates, preserving both normal and empty-log artwork. This removes the exposed lower background band in taller Mapperly panels. The original background is stretched to the list bounds; quest rows, search, scrollbar and border remain native.

0.1.17 uses solid charcoal button faces with thin bronze borders, without gradients or bevels. Toolbar widths follow the actual font measurements to keep labels readable; the zone heading reserves space for those widths. The close button is labelled X. Custom notes consume right-click to remove the marker without navigating to the continent; other pins retain normal map navigation.

0.1.16 fixes the Add note dialog for Forever?s `GetEditBox()` API. Enter saves a named note; Escape cancels. Adding while viewing another map returns to your character?s zone, and saving enables the custom-notes layer so the marker is visible. Blank names keep the dialog open. Regression tests cover the button-to-marker flow.

0.1.15 implements the approved **Classic raised** charcoal button design: separate beveled controls with gold labels, a consistent rim, hover brightening, pressed depth and persistent active highlights. The quest drawer uses the same style. A taller header provides padding around the controls; map and quest layouts account for it. See [the approved design](docs/button-design.md).

0.1.14 simplifies dungeon entrance tooltips to names and level ranges only. Zone headings and continent-hover labels now show recommended questing levels when available: client map levels first, then a bundled cited recommendation table. Cities and unknown zones stay unlabelled. These are recommendations; Forever quests can extend outside them. See [zone-level sources and limitations](Data/ZoneLevels-SOURCES.md).

0.1.13 keeps the quest pane at its native width (at least 333 UI units) with separate gutters, rather than squeezing its fixed-width search bar, quest counts and rows into 300 units or less. The bottom-right quest toggle is a larger raised icon button with an opening/closing arrow, highlighted open state and pressed feedback. Layout regressions cover both quest states, both map modes and several screen sizes; real-client appearance still needs verification.

# Earlier development changes

0.1.11 â€” development build

![Mapperly logo](Media/Logo.png)

Native world map enhancements for WoW Forever (Interface 16001).

0.1.11 groups all text actions in the top bar, ordered My location, Add note, Filters, Reveal, Lock, Settings, then size and close. The quest icon remains over the bottom-right viewport. Text buttons use thin bronze edges, consistent padding, softer dark fills and distinct hover/pressed/active states; the footer contains coordinates only. My location fits the current zone and explicitly restarts the native two-second player-arrow ping on every click, including repeated clicks while already viewing that zone.

0.1.10 adds a generated gold quest-symbol icon matching the painted marker set. Markers up to 24px use dedicated 32px textures; larger markers use 64px textures, both resampled directly from source artwork. Pixel alignment is enabled when supported. This reduces reliance on the client shrinking a large texture to tiny marker sizes; actual small-size clarity still needs checking in the client. All three texture tiers retain transparent backgrounds.

0.1.9 replaces the native inn and flight-master markers with generated transparent hearthstone and winged-boot artwork matching the other painted map symbols. Source PNGs and generation prompts are in `assets`; the install ZIP contains the two 128?128 RGBA TGA textures. All ten marker textures pass transparency and encoding checks.

0.1.8 replaces square inventory-art markers with a generated transparent map-symbol set: sailing boat, zeppelin, airship, portal, dungeon entrance, mail, note and zone exit. Transport records retain their subtype so each route uses the right symbol. Inns and flight masters retain the native transparent hearthstone and winged boot. Textures are uncompressed 128Ã—128 RGBA TGAs, drawn at the configured marker size (18px by default). Their alpha channels and encoding are checked by the test runner. Rebuild them with `python Mapperly/tools/build_markers.py`; the generated source atlas lives in `assets` and is excluded from the install ZIP.

0.1.7 changes the default marker size to 18px (saved sizes remain unchanged). Fixes movement-opacity flashing by removing the map from Blizzard's active and deferred movement-fade registries on each open; Mapperly alone applies its opacity preferences. Uses the client's movement-state API where available, with speed polling as a fallback. Settings sliders preview opacity immediately. Regression checks cover native-fader competition, repeated map opens, stop/start and enlarged mode.

0.1.6 uses the native transparent tracking artwork for inns (hearthstone) and flight masters (winged boot), replacing the square inventory icons. These client textures are also used by HandyNotes: https://github.com/Nevcairiel/HandyNotes/blob/master/HandyNotes_HandyNotes.lua .

0.1.5 uses a hearthstone icon for inns and boots for flight masters. Map text controls now have dark fills, gold-toned borders, larger Blizzard-font labels, padding, hover highlights and pressed feedback.

0.1.4 opens a dedicated draggable, Escape-closeable settings window from **Settings**. Map appearance groups coordinates, reveal, lock, quest visibility, compact size, marker size and stationary/moving opacity; size and opacity use sliders with explicit current values. Location layers provides the same category checkboxes as map filters. Changes save immediately; Reset map position and Done are available at the bottom. The quest-log action is a yellow quest-symbol overlay at the map viewport's bottom right, offset above existing fishing controls; its border highlights when open.

0.1.3 replaces raw canvas marker frames with registered MapCanvas POI pins. Native pin management now owns draw order, position and scaling. The filter count describes loaded locations, independently of its visibility checkbox; zero means no records for that category in the selected zone. `/mapperly debug` reports the loaded build, map ID and active pin positions/layers for troubleshooting.

The tiny item-picture controls are replaced with plain Blizzard-font labels: Quest log, Filters and Settings in the header; My location, Add note, Reveal and Lock in the footer. Size and close remain at the top right.

0.1.2 separates location filters from appearance settings and adds compact icon controls for quest log, locate, reveal, notes, position lock and settings. Red text buttons are removed. Filters contain only eight marker categories (with counts for the selected zone) and Show all/Hide all. Hover a control for its action; active quest/reveal/lock icons are highlighted.

Fixes world-coordinate axis order for bundled dungeon, transport and flight pins. Uses runtime-validated dungeon atlases with a spell-icon fallback instead of the previous unverified tracking texture. Reads inn and mailbox positions from an installed Questie database in small batches. Without Questie, inns and mailboxes still require recorded interactions or manual pins; there is no complete bundled database for them.

0.1.1 fixes the stale canvas zoom bounds after compact/enlarged switches. After the final viewport layout settles, Mapperly recalculates native canvas dimensions and resets to a centered full-zone view. This also applies when opening or closing the quest pane. Zoom and pan intentionally reset when changing layout.
