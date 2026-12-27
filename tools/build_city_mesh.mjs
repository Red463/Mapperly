// Recast runs only at build time. No external library is needed in WoW.
import fs from 'node:fs'
import {init} from '../output/city-build/node_modules/recast-navigation/index.mjs'
import {generateSoloNavMesh} from '../output/city-build/node_modules/recast-navigation/generators.mjs'

await init()
const bytes = fs.readFileSync(new URL('../output/city-build/faces.bin', import.meta.url))
const vertices = new Float32Array(bytes.buffer, bytes.byteOffset, bytes.byteLength / 4)
const indices = Uint32Array.from({length: vertices.length / 3}, (_, i) => i)
const result = generateSoloNavMesh(vertices, indices, {
  bounds: [[530, 84, 250], [1490, 180, 1140]],
  cs: 0.25, ch: 0.1, walkableSlopeAngle: 49, walkableHeight: 21,
  walkableClimb: 9, walkableRadius: 2, maxEdgeLen: 48,
  maxSimplificationError: 1.1, minRegionArea: 6, mergeRegionArea: 20,
  detailSampleDist: 6, detailSampleMaxError: 1, maxVertsPerPoly: 6
})
if (!result.success) throw Error(result.error)
const tile = result.navMesh.getTile(0)
const polygons = []
for (let i = 0; i < tile.header().polyCount(); i++) {
  const poly = tile.polys(i)
  const edges = []
  for (let j = 0; j < poly.vertCount(); j++) {
    const index = poly.verts(j) * 3
    // 0.05 yd units retain both the horizontal and vertical voxel lattices.
    const coord = k => Math.round(tile.verts(index + k) * 20)
    edges.push([coord(0), coord(2), coord(1), poly.neis(j) - 1])
  }
  polygons.push(edges)
}
result.navMesh.destroy()
// Keep only the largest connected street network. Roofs and isolated
// platforms must never compete with a reachable floor for an endpoint.
const seen = new Set()
const components = []
for (const id of polygons.keys()) {
  if (seen.has(id)) continue
  const queue = [id]
  seen.add(id)
  for (const curr of queue) {
    for (const [,,,next] of polygons[curr]) {
      if (next < 0 || seen.has(next)) continue
      seen.add(next)
      queue.push(next)
    }
  }
  components.push(queue)
}
components.sort((a,b) => b.length - a.length)
console.log(polygons.length, 'polygons, largest components', components.slice(0,8).map(c => c.length))
const main = components[0]
const ids = new Map(main.map((id,i) => [id, i+1]))
const rows = main.map(id => polygons[id].map(([x,y,h,n]) => [x,y,h,n < 0 ? 0 : ids.get(n)]))
fs.writeFileSync(new URL('../output/city-build/mesh.json', import.meta.url), JSON.stringify(rows))
