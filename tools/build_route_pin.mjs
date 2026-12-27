// Rasterize the destination glyph directly at UI texture sizes. The tip
// is 15/16 down the square, matching the anchor in RouteStyle.lua.
import fs from 'node:fs'

const ink = [6, 38, 46], turquoise = [38, 220, 193]
const lightGold = [255, 232, 139], gold = [255, 180, 51]
function pin(x, y) {
  // Coordinates in a 32-unit square. Tangents from the round head meet
  // at (16,30), with the same anchor for both texture sizes.
  const u = Math.abs(x - 16), v = y - 12
  const distance = v > 0 && u * 0.75 < v
    ? (18 - v) * 0.6 - u * 0.8
    : 10.8 - Math.hypot(u, v)
  if (distance < 0) return
  if (distance < 1.8) return ink
  // Keep the gold compass legible even in the 16-pixel minimap pin.
  if (Math.hypot(u, v) < 6.1) {
    const star = Math.max(u, Math.abs(v)) + 1.55 * Math.min(u, Math.abs(v))
    if (star > 5.25) return ink
    return x + v < 16 ? lightGold : gold
  }
  const shade = Math.max(0, (y - 16) / 12)
  return [turquoise[0] - 21*shade, turquoise[1] - 50*shade, turquoise[2] - 30*shade]
}

for (const size of [32, 64]) {
  const folder = new URL('../Media/Markers/Route/' + (size === 32 ? 'Small/' : ''), import.meta.url)
  fs.mkdirSync(folder, {recursive:true})
  const pixels = Buffer.alloc(18 + size * size * 4)
  pixels[2] = 2 // uncompressed true colour, bottom-left origin, BGRA
  pixels[12] = pixels[14] = size
  pixels[16] = 32
  pixels[17] = 8
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const sum = [0, 0, 0]
    let n = 0
    for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) {
      const rgb = pin((x + (i + .5)/8)*32/size, (y + (j + .5)/8)*32/size)
      if (!rgb) continue
      for (let k = 0; k < 3; k++) sum[k] += rgb[k]
      n++
    }
    const p = 18 + 4 * ((size - y - 1) * size + x)
    for (let k = 0; k < 3; k++) pixels[p+2-k] = n ? Math.round(sum[k]/n) : ink[k]
    pixels[p+3] = Math.round(255*n/64)
  }
  fs.writeFileSync(new URL('Destination.tga', folder), pixels)
}
