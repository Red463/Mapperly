# Zone exit review against Leatrix Maps for WoW Forever

7 December 2026 · Mapperly 1.2.16-preview.1 · Forever client data build 70959 · Interface 16001

Queried all 60 map IDs in the client inventory through Mapperly’s pin provider. The inventory includes 51 zone and city IDs, four battlegrounds and five overview IDs. Leatrix defines points of interest on 50 of those IDs. Compared all of its crossing arrows by origin, destination and both local coordinates at the published precision. Counts assume the exit layer is enabled and exclude additional live client links. [Leatrix Maps 1.60.39 Forever](https://www.curseforge.com/wow/addons/leatrix-maps/files/9959095)

## Findings

- **119 shared markers.** Every shared marker has the same destination and position. Neither list repeats an identical marker. Hillsbrad has five arrows in each addon, including the northern road and Ravenholdt Manor approaches to Alterac.
- **Five Leatrix-only arrows.** Four mark landmarks within a zone. The fifth marks the lethal Dun Morogh drop into Wetlands.
- **Four Mapperly-only arrows.** The Valley of Bones and Darkwhisper Gorge passages have a marker at each end. [Mapperly source notes](../Data/ZoneExits-SOURCES.md)
- **One overlapping-pin case reproduced offline.** With a simulated client link to Alterac at 54.8, 11.3, the native provider and Mapperly each acquired a pin at that point on the same Hillsbrad canvas. Mapperly alone still drew five exits. The test used both real refresh functions on a stub canvas. Maps affected in the running game require a live capture.
- **Mulgore.** Both addons mark four Thunder Bluff approaches on Mulgore and two returns on Thunder Bluff. Leatrix labels the four outside approaches north or south. Mapperly calls them lifts. The comparison confirms four different positions. A field check would establish which of them lead to the same physical lift.
- **Asymmetric destination lists.** Both addons show Orgrimmar to the Barrens, Redridge to Swamp of Sorrows, and Moonglade to Felwood without a reciprocal marker. The Moonglade passage also leads toward Winterspring through Timbermaw Hold. The marker lists alone do not establish a travel restriction.

## Map inventory

Shared counts require the same destination and position. The table includes zero-exit maps and alternate IDs.

| Map | ID | Leatrix | Mapperly | Shared |
|---|---:|---:|---:|---:|
| Alterac Mountains | 1416 | 3 | 3 | 3 |
| Alterac Valley | 1459 | 0 | 0 | 0 |
| Arathi Basin | 1461 | 0 | 0 | 0 |
| Arathi Highlands | 1417 | 3 | 2 | 2 |
| Ashenvale | 1440 | 7 | 7 | 7 |
| Azeroth | 947 | 0 | 0 | 0 |
| Azshara | 1447 | 1 | 1 | 1 |
| Badlands | 1418 | 3 | 3 | 3 |
| Blasted Lands | 1419 | 1 | 1 | 1 |
| Burning Steppes | 1428 | 2 | 2 | 2 |
| Darkshore | 1439 | 3 | 3 | 3 |
| Darkspear Islands | 2524 | 0 | 0 | 0 |
| Darnassus | 1457 | 2 | 2 | 2 |
| Deadwind Pass | 1430 | 2 | 2 | 2 |
| Desolace | 1443 | 2 | 3 | 2 |
| Dun Morogh | 1426 | 4 | 3 | 3 |
| Durotar | 1411 | 2 | 2 | 2 |
| Duskwood | 1431 | 4 | 4 | 4 |
| Dustwallow Marsh | 1445 | 1 | 1 | 1 |
| Eastern Kingdoms | 1415 | 0 | 0 | 0 |
| Eastern Kingdoms | 1463 | 0 | 0 | 0 |
| Eastern Plaguelands | 1423 | 1 | 1 | 1 |
| Elwynn Forest | 1429 | 3 | 3 | 3 |
| Felwood | 1448 | 2 | 2 | 2 |
| Feralas | 1444 | 2 | 2 | 2 |
| Hillsbrad Foothills | 1424 | 5 | 5 | 5 |
| Ironforge | 1455 | 1 | 1 | 1 |
| Kalimdor | 1414 | 0 | 0 | 0 |
| Kalimdor | 1464 | 0 | 0 | 0 |
| Loch Modan | 1432 | 5 | 5 | 5 |
| Moonglade | 1450 | 1 | 1 | 1 |
| Mount Hyjal | 2482 | 0 | 1 | 0 |
| Mulgore | 1412 | 5 | 5 | 5 |
| Orgrimmar | 1454 | 2 | 2 | 2 |
| Redridge Mountains | 1433 | 6 | 6 | 6 |
| Riverglades | 2548 | 3 | 3 | 3 |
| Searing Gorge | 1427 | 3 | 3 | 3 |
| Shen'dralas | 2652 | 0 | 1 | 0 |
| Silithus | 1451 | 1 | 1 | 1 |
| Silverpine Forest | 1421 | 2 | 2 | 2 |
| Stonetalon Mountains | 1442 | 4 | 3 | 3 |
| Stormwind City | 1453 | 1 | 1 | 1 |
| Stranglethorn Vale | 1434 | 1 | 1 | 1 |
| Swamp of Sorrows | 1435 | 2 | 2 | 2 |
| Tanaris | 1446 | 2 | 2 | 2 |
| Teldrassil | 1438 | 2 | 2 | 2 |
| The Barrens | 1413 | 6 | 6 | 6 |
| The Hinterlands | 1425 | 4 | 2 | 2 |
| Thousand Needles | 1441 | 3 | 3 | 3 |
| Thunder Bluff | 1456 | 2 | 2 | 2 |
| Tirisfal Glades | 1420 | 3 | 3 | 3 |
| Un'Goro Crater | 1449 | 2 | 2 | 2 |
| Undercity | 1458 | 1 | 1 | 1 |
| Warsong Gulch | 1460 | 0 | 0 | 0 |
| Western Plaguelands | 1422 | 4 | 4 | 4 |
| Westfall | 1436 | 2 | 2 | 2 |
| Wetlands | 1437 | 2 | 2 | 2 |
| Winterspring | 1452 | 1 | 2 | 1 |
| Zephras Isle | 2521 | 0 | 0 | 0 |
| Zephras Isle | 2665 | 0 | 0 | 0 |
| **Total** | | **124** | **123** | **119** |

## Individual markers

Coordinates are local map percentages.

| Origin | Destination or landmark | X | Y | Result |
|---|---|---:|---:|---|
| Alterac Mountains | Hillsbrad Foothills | 51.8 | 68.8 | Match |
| Alterac Mountains | Hillsbrad Foothills — Ravenholdt Manor | 81.7 | 77.5 | Match |
| Alterac Mountains | Western Plaguelands | 80.7 | 34.2 | Match |
| Arathi Highlands | Faldir's Cove | 29.6 | 67.5 | Leatrix only, within this zone |
| Arathi Highlands | Hillsbrad Foothills | 20.9 | 30.6 | Match |
| Arathi Highlands | Wetlands — Thandol Span | 45.4 | 88.9 | Match |
| Ashenvale | Azshara | 94.2 | 47.3 | Match |
| Ashenvale | Darkshore — Twilight Shore | 9.5 | 10.7 | Match |
| Ashenvale | Darkshore | 20.6 | 16.1 | Match |
| Ashenvale | Darkshore | 29.1 | 14.8 | Match |
| Ashenvale | Felwood | 55.8 | 30.2 | Match |
| Ashenvale | Stonetalon Mountains — The Talondeep Path | 42.3 | 71.1 | Match |
| Ashenvale | The Barrens | 68.6 | 86.8 | Match |
| Azshara | Ashenvale | 10.6 | 75.3 | Match |
| Badlands | Loch Modan | 51.1 | 14.8 | Match |
| Badlands | Riverglades — Twilight's Shroud | 54.8 | 92.5 | Match |
| Badlands | Searing Gorge | 5.3 | 61.1 | Match |
| Blasted Lands | Swamp of Sorrows | 52.2 | 10.7 | Match |
| Burning Steppes | Redridge Mountains | 78.3 | 77.8 | Match |
| Burning Steppes | Searing Gorge — Blackrock Mountain | 31.9 | 50.4 | Match |
| Darkshore | Ashenvale — The Zoram Strand | 27.7 | 92.9 | Match |
| Darkshore | Ashenvale | 37.5 | 94.8 | Match |
| Darkshore | Ashenvale | 43.3 | 94.0 | Match |
| Darnassus | Teldrassil — Rut'theran Village | 30.3 | 41.4 | Match |
| Darnassus | Teldrassil | 86.9 | 35.8 | Match |
| Deadwind Pass | Duskwood | 32.0 | 35.3 | Match |
| Deadwind Pass | Swamp of Sorrows | 58.8 | 42.2 | Match |
| Desolace | Feralas | 41.6 | 94.4 | Match |
| Desolace | Shen'dralas — Valley of Bones | 58.8 | 88.7 | Mapperly only |
| Desolace | Stonetalon Mountains | 53.4 | 5.9 | Match |
| Dun Morogh | Ironforge | 53.3 | 35.1 | Match |
| Dun Morogh | Loch Modan — South Gate Pass | 82.2 | 53.5 | Match |
| Dun Morogh | Loch Modan — North Gate Pass | 84.3 | 31.1 | Match |
| Dun Morogh | Wetlands | 30.5 | 34.5 | Leatrix only, lethal drop |
| Durotar | Orgrimmar | 45.5 | 12.3 | Match |
| Durotar | The Barrens | 35.1 | 42.4 | Match |
| Duskwood | Deadwind Pass | 88.4 | 40.9 | Match |
| Duskwood | Redridge Mountains | 94.2 | 10.3 | Match |
| Duskwood | Stranglethorn Vale | 44.6 | 87.9 | Match |
| Duskwood | Westfall | 7.9 | 63.8 | Match |
| Dustwallow Marsh | The Barrens | 30.0 | 47.1 | Match |
| Eastern Plaguelands | Western Plaguelands | 11.8 | 61.5 | Match |
| Elwynn Forest | Redridge Mountains | 93.2 | 72.3 | Match |
| Elwynn Forest | Stormwind City | 32.2 | 49.7 | Match |
| Elwynn Forest | Westfall | 21.0 | 79.6 | Match |
| Felwood | Ashenvale | 54.5 | 89.2 | Match |
| Felwood | Winterspring — Timbermaw Hold | 65.0 | 8.3 | Match |
| Feralas | Desolace | 44.9 | 7.7 | Match |
| Feralas | Thousand Needles | 88.7 | 41.1 | Match |
| Hillsbrad Foothills | Alterac Mountains | 54.8 | 11.3 | Match |
| Hillsbrad Foothills | Alterac Mountains — Ravenholdt Manor | 75.5 | 24.6 | Match |
| Hillsbrad Foothills | Arathi Highlands | 81.0 | 56.1 | Match |
| Hillsbrad Foothills | Silverpine Forest | 13.7 | 46.2 | Match |
| Hillsbrad Foothills | The Hinterlands | 84.6 | 31.8 | Match |
| Ironforge | Dun Morogh | 21.9 | 77.5 | Match |
| Loch Modan | Badlands | 46.8 | 76.9 | Match |
| Loch Modan | Dun Morogh — North Gate Pass | 20.4 | 17.4 | Match |
| Loch Modan | Dun Morogh — South Gate Pass | 21.5 | 66.2 | Match |
| Loch Modan | Searing Gorge — Stonewrought Pass (Key to Searing Gorge required) | 18.4 | 83.0 | Match |
| Loch Modan | Wetlands — Dun Algaz | 25.4 | 10.9 | Match |
| Moonglade | Felwood — Timbermaw Hold also leads to Winterspring. | 35.7 | 72.4 | Match |
| Mount Hyjal | Winterspring — Darkwhisper Gorge tunnel | 85.2 | 73.6 | Mapperly only |
| Mulgore | The Barrens | 64.9 | 64.0 | Match |
| Mulgore | Thunder Bluff — South lifts | 35.5 | 36.0 | Match |
| Mulgore | Thunder Bluff — South lifts | 38.4 | 40.8 | Match |
| Mulgore | Thunder Bluff — North lifts | 39.5 | 29.4 | Match |
| Mulgore | Thunder Bluff — North lifts | 42.3 | 29.8 | Match |
| Orgrimmar | Durotar | 52.4 | 83.7 | Match |
| Orgrimmar | The Barrens | 18.1 | 60.6 | Match |
| Redridge Mountains | Burning Steppes — Blackrock Pass | 41.7 | 7.1 | Match |
| Redridge Mountains | Duskwood — Darkshire | 2.2 | 90.6 | Match |
| Redridge Mountains | Elwynn Forest — Eastvale Logging Camp | 3.0 | 72.3 | Match |
| Redridge Mountains | Riverglades — Blackrock Pass | 44.8 | 9.8 | Match |
| Redridge Mountains | Riverglades — Redridge Pass | 66.4 | 18.6 | Match |
| Redridge Mountains | Swamp of Sorrows — Redridge Pass | 96.5 | 70.1 | Match |
| Riverglades | Badlands — North of Twilight's Shroud | 32.0 | 30.2 | Match |
| Riverglades | Redridge Mountains — Blackrock Pass | 16.3 | 69.0 | Match |
| Riverglades | Redridge Mountains — Redridge Pass | 25.3 | 72.8 | Match |
| Searing Gorge | Badlands | 68.8 | 53.9 | Match |
| Searing Gorge | Burning Steppes — Blackrock Mountain | 33.6 | 79.0 | Match |
| Searing Gorge | Loch Modan — Stonewrought Pass (Key to Searing Gorge required) | 78.5 | 17.4 | Match |
| Shen'dralas | Desolace — Valley of Bones | 21.2 | 22.4 | Mapperly only |
| Silithus | Un'Goro Crater | 82.4 | 16.0 | Match |
| Silverpine Forest | Hillsbrad Foothills | 66.3 | 79.8 | Match |
| Silverpine Forest | Tirisfal Glades | 67.7 | 5.0 | Match |
| Stonetalon Mountains | Ashenvale — The Talondeep Path | 78.2 | 42.8 | Match |
| Stonetalon Mountains | Desolace | 30.4 | 75.4 | Match |
| Stonetalon Mountains | Sun Rock Retreat | 37.9 | 67.8 | Leatrix only, within this zone |
| Stonetalon Mountains | The Barrens | 80.2 | 92.4 | Match |
| Stormwind City | Elwynn Forest | 74.5 | 92.3 | Match |
| Stranglethorn Vale | Duskwood | 39.2 | 6.5 | Match |
| Swamp of Sorrows | Blasted Lands | 33.4 | 74.8 | Match |
| Swamp of Sorrows | Deadwind Pass | 3.7 | 61.1 | Match |
| Tanaris | Thousand Needles | 50.6 | 24.4 | Match |
| Tanaris | Un'Goro Crater | 27.1 | 57.7 | Match |
| Teldrassil | Darnassus | 36.2 | 54.4 | Match |
| Teldrassil | Darnassus | 55.9 | 89.7 | Match |
| The Barrens | Ashenvale | 48.8 | 7.1 | Match |
| The Barrens | Durotar | 62.6 | 19.2 | Match |
| The Barrens | Dustwallow Marsh | 49.8 | 78.4 | Match |
| The Barrens | Mulgore | 41.2 | 58.6 | Match |
| The Barrens | Stonetalon Mountains | 36.3 | 27.5 | Match |
| The Barrens | Thousand Needles — The Great Lift | 44.1 | 91.5 | Match |
| The Hinterlands | Hillsbrad Foothills | 6.4 | 61.5 | Match |
| The Hinterlands | The Overlook Cliffs | 70.6 | 63.7 | Leatrix only, within this zone |
| The Hinterlands | The Hinterlands | 76.9 | 61.0 | Leatrix only, within this zone |
| The Hinterlands | Western Plaguelands | 24.1 | 30.4 | Match |
| Thousand Needles | Feralas | 8.3 | 11.9 | Match |
| Thousand Needles | Tanaris | 74.9 | 93.3 | Match |
| Thousand Needles | The Barrens — The Great Lift | 32.2 | 23.9 | Match |
| Thunder Bluff | Mulgore — South lifts | 35.7 | 62.8 | Match |
| Thunder Bluff | Mulgore — North lifts | 51.3 | 31.3 | Match |
| Tirisfal Glades | Silverpine Forest | 54.9 | 72.7 | Match |
| Tirisfal Glades | Undercity | 61.9 | 65.0 | Match |
| Tirisfal Glades | Western Plaguelands — The Bulwark | 83.4 | 70.6 | Match |
| Un'Goro Crater | Silithus | 29.4 | 22.3 | Match |
| Un'Goro Crater | Tanaris | 70.5 | 78.6 | Match |
| Undercity | Tirisfal Glades | 66.2 | 5.2 | Match |
| Western Plaguelands | Alterac Mountains | 44.1 | 87.1 | Match |
| Western Plaguelands | Eastern Plaguelands | 69.7 | 50.3 | Match |
| Western Plaguelands | The Hinterlands | 65.3 | 86.4 | Match |
| Western Plaguelands | Tirisfal Glades — The Bulwark | 28.6 | 57.5 | Match |
| Westfall | Duskwood | 67.9 | 62.8 | Match |
| Westfall | Elwynn Forest | 62.0 | 17.9 | Match |
| Wetlands | Arathi Highlands — Thandol Span | 51.3 | 10.3 | Match |
| Wetlands | Loch Modan — Dun Algaz | 56.0 | 70.3 | Match |
| Winterspring | Felwood — Timbermaw Hold | 27.9 | 34.5 | Match |
| Winterspring | Mount Hyjal — Darkwhisper Gorge tunnel | 51.0 | 83.9 | Mapperly only |
