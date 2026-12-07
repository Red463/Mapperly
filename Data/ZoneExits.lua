local _, A = ...
-- Destination map, local X and Y (percent), optional passage name or access note.
-- Sources and inclusion criteria: Data/ZoneExits-SOURCES.md
A.ZoneExitLocations = {
    [1411] = { -- Durotar
        {1413, 35.1, 42.4},
        {1454, 45.5, 12.3},
    },
    [1412] = { -- Mulgore
        {1413, 64.9, 64.0},
        {1456, 35.5, 36.0, "South lifts"},
        {1456, 38.4, 40.8, "South lifts"},
        {1456, 39.5, 29.4, "North lifts"},
        {1456, 42.3, 29.8, "North lifts"},
    },
    [1413] = { -- The Barrens
        {1411, 62.6, 19.2},
        {1412, 41.2, 58.6},
        {1440, 48.8, 7.1},
        {1441, 44.1, 91.5, "The Great Lift"},
        {1442, 36.3, 27.5},
        {1445, 49.8, 78.4},
    },
    [1416] = { -- Alterac Mountains
        {1422, 80.7, 34.2},
        {1424, 51.8, 68.8},
        {1424, 81.7, 77.5, "Ravenholdt Manor"},
    },
    [1417] = { -- Arathi Highlands
        {1424, 20.9, 30.6},
        {1437, 45.4, 88.9, "Thandol Span"},
    },
    [1418] = { -- Badlands
        {1427, 5.3, 61.1},
        {1432, 51.1, 14.8},
        {2548, 54.8, 92.5, "Twilight's Shroud"},
    },
    [1419] = { -- Blasted Lands
        {1435, 52.2, 10.7},
    },
    [1420] = { -- Tirisfal Glades
        {1421, 54.9, 72.7},
        {1422, 83.4, 70.6, "The Bulwark"},
        {1458, 61.9, 65.0},
    },
    [1421] = { -- Silverpine Forest
        {1420, 67.7, 5.0},
        {1424, 66.3, 79.8},
    },
    [1422] = { -- Western Plaguelands
        {1416, 44.1, 87.1},
        {1420, 28.6, 57.5, "The Bulwark"},
        {1423, 69.7, 50.3},
        {1425, 65.3, 86.4},
    },
    [1423] = { -- Eastern Plaguelands
        {1422, 11.8, 61.5},
    },
    [1424] = { -- Hillsbrad Foothills
        {1416, 54.8, 11.3},
        {1416, 75.5, 24.6, "Ravenholdt Manor"},
        {1417, 81.0, 56.1},
        {1421, 13.7, 46.2},
        {1425, 84.6, 31.8},
    },
    [1425] = { -- The Hinterlands
        {1422, 24.1, 30.4},
        {1424, 6.4, 61.5},
    },
    [1426] = { -- Dun Morogh
        {1432, 82.2, 53.5, "South Gate Pass"},
        {1432, 84.3, 31.1, "North Gate Pass"},
        {1455, 53.3, 35.1},
    },
    [1427] = { -- Searing Gorge
        {1418, 68.8, 53.9},
        {1428, 33.6, 79.0, "Blackrock Mountain"},
        {1432, 78.5, 17.4, "Stonewrought Pass (Key to Searing Gorge required)"},
    },
    [1428] = { -- Burning Steppes
        {1427, 31.9, 50.4, "Blackrock Mountain"},
        {1433, 78.3, 77.8},
    },
    [1429] = { -- Elwynn Forest
        {1433, 93.2, 72.3},
        {1436, 21.0, 79.6},
        {1453, 32.2, 49.7},
    },
    [1430] = { -- Deadwind Pass
        {1431, 32.0, 35.3},
        {1435, 58.8, 42.2},
    },
    [1431] = { -- Duskwood
        {1430, 88.4, 40.9},
        {1433, 94.2, 10.3},
        {1434, 44.6, 87.9},
        {1436, 7.9, 63.8},
    },
    [1432] = { -- Loch Modan
        {1418, 46.8, 76.9},
        {1426, 20.4, 17.4, "North Gate Pass"},
        {1426, 21.5, 66.2, "South Gate Pass"},
        {1427, 18.4, 83.0, "Stonewrought Pass (Key to Searing Gorge required)"},
        {1437, 25.4, 10.9, "Dun Algaz"},
    },
    [1433] = { -- Redridge Mountains
        {1428, 41.7, 7.1, "Blackrock Pass"},
        {1429, 3.0, 72.3, "Eastvale Logging Camp"},
        {1431, 2.2, 90.6, "Darkshire"},
        {1435, 96.5, 70.1, "Redridge Pass"},
        {2548, 44.8, 9.8, "Blackrock Pass"},
        {2548, 66.4, 18.6, "Redridge Pass"},
    },
    [1434] = { -- Stranglethorn Vale
        {1431, 39.2, 6.5},
    },
    [1435] = { -- Swamp of Sorrows
        {1419, 33.4, 74.8},
        {1430, 3.7, 61.1},
    },
    [1436] = { -- Westfall
        {1429, 62.0, 17.9},
        {1431, 67.9, 62.8},
    },
    [1437] = { -- Wetlands
        {1417, 51.3, 10.3, "Thandol Span"},
        {1432, 56.0, 70.3, "Dun Algaz"},
    },
    [1438] = { -- Teldrassil
        {1457, 36.2, 54.4},
        {1457, 55.9, 89.7},
    },
    [1439] = { -- Darkshore
        {1440, 27.7, 92.9, "The Zoram Strand"},
        {1440, 37.5, 94.8},
        {1440, 43.3, 94.0},
    },
    [1440] = { -- Ashenvale
        {1413, 68.6, 86.8},
        {1439, 9.5, 10.7, "Twilight Shore"},
        {1439, 20.6, 16.1},
        {1439, 29.1, 14.8},
        {1442, 42.3, 71.1, "The Talondeep Path"},
        {1447, 94.2, 47.3},
        {1448, 55.8, 30.2},
    },
    [1441] = { -- Thousand Needles
        {1413, 32.2, 23.9, "The Great Lift"},
        {1444, 8.3, 11.9},
        {1446, 74.9, 93.3},
    },
    [1442] = { -- Stonetalon Mountains
        {1413, 80.2, 92.4},
        {1440, 78.2, 42.8, "The Talondeep Path"},
        {1443, 30.4, 75.4},
    },
    [1443] = { -- Desolace
        {1442, 53.4, 5.9},
        {1444, 41.6, 94.4},
        {2652, 58.8, 88.7, "Valley of Bones"},
    },
    [1444] = { -- Feralas
        {1441, 88.7, 41.1},
        {1443, 44.9, 7.7},
    },
    [1445] = { -- Dustwallow Marsh
        {1413, 30.0, 47.1},
    },
    [1446] = { -- Tanaris
        {1441, 50.6, 24.4},
        {1449, 27.1, 57.7},
    },
    [1447] = { -- Azshara
        {1440, 10.6, 75.3},
    },
    [1448] = { -- Felwood
        {1440, 54.5, 89.2},
        {1452, 65.0, 8.3, "Timbermaw Hold"},
    },
    [1449] = { -- Un'Goro Crater
        {1446, 70.5, 78.6},
        {1451, 29.4, 22.3},
    },
    [1450] = { -- Moonglade
        {1448, 35.7, 72.4, "Timbermaw Hold also leads to Winterspring."},
    },
    [1451] = { -- Silithus
        {1449, 82.4, 16.0},
    },
    [1452] = { -- Winterspring
        {2482, 51.0, 83.9, "Darkwhisper Gorge tunnel"},
        {1448, 27.9, 34.5, "Timbermaw Hold"},
    },
    [1453] = { -- Stormwind City
        {1429, 74.5, 92.3},
    },
    [1454] = { -- Orgrimmar
        {1411, 52.4, 83.7},
        {1413, 18.1, 60.6},
    },
    [1455] = { -- Ironforge
        {1426, 21.9, 77.5},
    },
    [1456] = { -- Thunder Bluff
        {1412, 35.7, 62.8, "South lifts"},
        {1412, 51.3, 31.3, "North lifts"},
    },
    [1457] = { -- Darnassus
        {1438, 30.3, 41.4, "Rut'theran Village"},
        {1438, 86.9, 35.8},
    },
    [1458] = { -- Undercity
        {1420, 66.2, 5.2},
    },
    [2482] = { -- Mount Hyjal
        {1452, 85.2, 73.6, "Darkwhisper Gorge tunnel"},
    },
    [2548] = { -- Riverglades
        {1418, 32.0, 30.2, "North of Twilight's Shroud"},
        {1433, 16.3, 69.0, "Blackrock Pass"},
        {1433, 25.3, 72.8, "Redridge Pass"},
    },
    [2652] = { -- Shen'dralas
        {1443, 21.2, 22.4, "Valley of Bones"},
    },
}
