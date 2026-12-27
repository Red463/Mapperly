# World walking geometry

The inputs are the local WoW Forever 1.60.1.70959 snapshot in `../output/forever-datamine-70959`, the placement inventories in `../output/bridges-and-crossings-70959/map-*.json` and the 55 local map records in `tools/roads/zones.json`. The extraction reads root ADT heights, holes and liquid layers, WMO group collision, default embedded doodads and placed M2 collision. The game installation is read-only. The addon ships the derived navigation graph. It has no runtime dependency on the extraction tools or another navigation addon.

## Rebuild

Use a fresh `output/world-build` directory for changed inputs or bake settings. Existing terrain and mesh intermediates are reused on restart. The [Recast](https://github.com/isaac-mason/recast-navigation-js) dependency is shared with the [Stormwind build](CityMesh-SOURCES.md).

```sh
npm install --ignore-scripts --no-fund --no-audit --prefix output/city-build recast-navigation@0.44.0
python tools/world_geometry.py
node tools/world_tiles.mjs 30 489 529 2991 2997 0 1
node tools/pack_world.mjs Islands East West
python tests/world_mesh_data.py
python tests/world_mesh.py
```

Inspect `output/world-build/errors.json` before packaging. The three companion folders belong beside Mapperly in Interface/AddOns. Each registers its data after loading on demand.

| Pack | Instances | Populated tiles | Polygons |
| --- | --- | ---: | ---: |
| Mapperly_Mesh_East | 0 | 442 | 1,347,218 |
| Mapperly_Mesh_West | 1 | 598 | 1,634,408 |
| Mapperly_Mesh_Islands | 30, 489, 529, 2991, 2997 | 103 | 145,713 |

## Geometry and runtime

The compiler reads 1,472 native terrain tiles. Tiles with no retained surfaces are omitted. Each tile covers 533.33 yards. The horizontal sample spacing is about 0.52 yards outdoors and 0.26 on capital tiles. Height samples use 0.2 yards where the vertical span permits. The character radius is about 0.52 yards, headroom is at least 2.1 yards, climb is one yard and the maximum slope is 49 degrees. The bake omits terrain cells whose centres lie below the sampled liquid level. Adjacent tile edges must overlap and agree within one yard in height at both ends. Components below 12 polygons are removed after joining tiles.

The regional files contain zlib-compressed base64 strings. Each loaded pack stays in memory until reload. The three together contain roughly 116 MiB of encoded data. A separate 6 MiB cache holds decompressed tile strings, with up to 512 expanded polygons for steering. Each tile has a 16 by 16 spatial index and a directory of polygon records. The records contain centres, connected region IDs, vertices and neighbour references. Overlapping maps project into the same tile space. Stormwind uses its dedicated higher-resolution graph.

Smart routing searches the connected surfaces, tightens the path through shared edges and checks each straight segment. A measured altitude helps select the floor. With no altitude, projection favours larger connected surfaces at the start and uses the current segment for guidance. Pins can project up to four yards onto a reachable floor. Service and quest routing keep the original pin where possible. Both map projections must confirm the additional Stormwind and Orgrimmar gate crossings. Journeys retain existing transport rules, bridge corridors and dock handoffs. For longer itineraries the planner can use terrain to rank approaches before refining selected legs within the shared search budget.

## Limits

Local coverage includes the supported battleground maps, islands and map aliases. Overview maps continue to resolve to local maps. Separately instanced dungeons and raids without routable map data are outside this build. Coverage varies within each map. Unknown altitude, doors, moving objects, non-default model sets, water inside buildings, small obstacles and changes since build 70959 can affect a route. Water sampling cannot establish every shoreline or indoor pool. The map arrow gives guidance and does not move the character. Missing or disabled packs, unavailable decoding APIs, first use during combat and unconfirmed paths can leave a leg on the existing terrain or access guidance.
