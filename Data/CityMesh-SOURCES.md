# Stormwind walking mesh

Mapperly builds its own connected floor graph from the read-only WoW Forever 1.60.1.70959 snapshot. Map 1453 uses the bounds in `tools/roads/zones.json`. The placement inventory is `../output/bridges-and-crossings-70959/map-0.json` relative to the checkout. The city model is file 7962574, placement 10047. All 289 base-detail groups and the single default set of 6,106 doodad placements contribute 441,467 collision triangles. The compiler reads the native group collision flags, transforms embedded M2 collision geometry and uses the existing placement conventions from `tools/bridge_geometry.py`.

## Rebuild

From the checkout with the placement inventory and `../output/forever-datamine-70959` snapshot in place, run

```sh
npm install --ignore-scripts --no-fund --no-audit --prefix output/city-build recast-navigation@0.44.0
python tools/city_geometry.py
python tests/city_mesh.py
```

The build uses [recast-navigation-js](https://github.com/isaac-mason/recast-navigation-js) offline. The npm modules, intermediate collision triangles and JSON stay in the ignored build directory. The addon loads the generated graph and uses its own Lua search and steering code. Polestar is independent of this build.

## Geometry

The input axes are east, height and south in yards. Horizontal voxels are 0.25 yd and vertical voxels are 0.1 yd. The agent has a 0.5 yd radius, 2.1 yd headroom, 0.9 yd climb and 49 degree slope limit. Shared edges must be reciprocal, with matching coordinates and height. The packer checks convex winding and removes polygons with a vertex or centre below a marked liquid surface in the model. It keeps the largest connected component after filtering, with 14,021 polygons. Small liquid overlaps can escape sampling.

Each record starts with its centre followed by clockwise vertices and the neighbour across each outgoing edge. Coordinates use 0.05 yd units. Each horizontal coordinate and neighbour ID occupies three base-64 digits, height two. Zero means a boundary. A 16-yard spatial index bounds local lookups. The runtime decodes vertices into a cache of at most 512 polygons, searches the packed graph with A*, tightens the corridor with a funnel and checks every straight segment across the connected surfaces.

## Coverage

This graph handles Stormwind walking legs. It excludes the lower harbour, disconnected interiors and surfaces outside the build bounds. The [world planner](WorldMesh-SOURCES.md) can use this graph to approach transport stops and the city gate. A starting position must be within 1.5 yd of the graph. The endpoint can project up to 4 yd to a reachable surface. This is an approximate approach and cannot verify interaction through a counter or wall. The route ends on the floor instead of extending to the original pin. Altitude helps distinguish floors when available. With zero or unavailable altitude the initial choice uses horizontal proximity, preferring the lower floor on a tie. Subsequent guidance estimates height along the active segment.

Dynamic objects, other placements, character size, changed client geometry and unknown floor levels can affect actual passage. A useful client check is to walk from the Trade District inn to the Old Town mailbox, then to the Cathedral and back through the inn entrance. Check that the arrow retains doorway and bridge turns, recovers after a detour and resumes after pausing on the stairs.
