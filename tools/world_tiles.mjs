// Bake each native ADT with overlapping terrain and collision. Recast's
// border regions remove the overlaps and leave portals at exact tile edges.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import { Worker, isMainThread, parentPort } from 'node:worker_threads'
import * as rc from '../output/city-build/node_modules/@recast-navigation/core/dist/index.mjs'

const out = new URL('../output/world-build/',import.meta.url)
const file = name => new URL(name,out)
const json = name => JSON.parse(fs.readFileSync(file(name)))
const T = 1600/3
const zones = json('../../tools/roads/zones.json').zones
const models = new Map()

function soup(instance,tx,ty) {
  const verts=[],idx=[]
  let bottom=Infinity,top=-Infinity
  function vertex(x,z,y) {
    const id=verts.length/3
    verts.push(x,z,y)
    bottom=Math.min(bottom,z)
    top=Math.max(top,z)
    return id
  }
  const S=T/128
  for (let dx=-1;dx<=1;dx++) for(let dy=-1;dy<=1;dy++) {
    const src=file(instance+'/'+(tx+dx)+'-'+(ty+dy)+'.adt')
    if(!fs.existsSync(src)) continue
    const buf=fs.readFileSync(src)
    const data=new Float32Array(buf.buffer,buf.byteOffset,buf.length/4)
    for(let j=dy<0?15:0;j<(dy>0?1:16);j++) for(let i=dx<0?15:0;i<(dx>0?1:16);i++) {
      const start=(j*16+i)*211
      for(let y=0;y<8;y++) for(let x=0;x<8;x++) {
        const u=128*dx+8*i+x,v=128*dy+8*j+y
        if(u < -2 || v < -2 || u>129 || v>129) continue
        if(buf[start*4+580+y] & (1<<x)) continue
        const h=start+17*y+x
        const water=data[start+147+8*y+x]
        if(water && data[h+9]<water-4096+.1) continue
        const a=vertex(u*S,data[h],v*S)
        vertex((u+1)*S,data[h+1],v*S)
        vertex((u+1)*S,data[h+18],(v+1)*S)
        vertex(u*S,data[h+17],(v+1)*S)
        vertex((u+.5)*S,data[h+9],(v+.5)*S)
        idx.push(a,a+4,a+1,a+1,a+4,a+2,a+2,a+4,a+3,a+3,a+4,a)
      }
    }
  }
  for(const [key,cx,cz,cy,ax,az,ay,bx,bz,by,dx,dz,dy] of json(instance+'/'+tx+'-'+ty+'.json')) {
    let model=models.get(key)
    if(!model) {
      const buf=fs.readFileSync(file('models/'+key))
      const count=buf.readUInt32LE()
      const points=new Float32Array(buf.buffer,buf.byteOffset+4,3*count)
      const indices=new Uint16Array(buf.buffer,buf.byteOffset+4+count*12,(buf.length-4-count*12)/2)
      model={points,indices}
      if(models.size>1800) models.clear()
      models.set(key,model)
    }
    const {points,indices}=model
    const first=verts.length/3
    for(let k=0;k<points.length;k+=3) {
      const a=points[k],b=points[k+1],d=points[k+2]
      vertex(cx-tx*T+a*ax+b*bx+d*dx,cz+a*az+b*bz+d*dz,cy-ty*T+a*ay+b*by+d*dy)
    }
    for(let k=0;k<indices.length;k++) idx.push(first+indices[k])
  }
  return {verts,idx,bottom,top}
}

function bake(instance,x,y) {
  const {verts,idx,bottom,top}=soup(instance,x,y)
  if(!idx.length) return []
  const fine=zones.some(z=>z.id>=1453&&z.id<=1458&&z.terrainMap===instance&&
    (32-x)*T>z.east&&(31-x)*T<z.west&&(32-y)*T>z.south&&(31-y)*T<z.north)
  const size=fine?2048:1024,cs=T/size,border=6
  const z0=Math.floor(bottom)-2
  // Hyjal's vertical span can exceed Recast's 13-bit span height.
  const climb=Math.min(5,Math.floor(8189/(top-z0)))
  assert(climb>=1,'height range')
  const ch=1/climb, headroom=Math.ceil(2.1*climb)
  const ctx=new rc.RecastBuildContext()
  const field=rc.allocHeightfield()
  assert(rc.createHeightfield(ctx,field,size+border*2,size+border*2,
    [-border*cs,z0,-border*cs],[T+border*cs,top+2,T+border*cs],cs,ch))
  const positions=new rc.VerticesArray(),triangles=new rc.TrianglesArray(),areas=new rc.TriangleAreasArray()
  positions.copy(verts)
  triangles.copy(idx)
  areas.resize(idx.length/3)
  rc.markWalkableTriangles(ctx,49,positions,verts.length/3,triangles,idx.length/3,areas)
  assert(rc.rasterizeTriangles(ctx,positions,verts.length/3,triangles,areas,idx.length/3,field,climb))
  positions.destroy();triangles.destroy();areas.destroy()
  rc.filterLowHangingWalkableObstacles(ctx,climb,field)
  rc.filterLedgeSpans(ctx,headroom,climb,field)
  rc.filterWalkableLowHeightSpans(ctx,headroom,field)
  const compact=rc.allocCompactHeightfield()
  assert(rc.buildCompactHeightfield(ctx,headroom,climb,field,compact))
  rc.freeHeightfield(field)
  assert(rc.erodeWalkableArea(ctx,fine?2:1,compact))
  assert(rc.buildDistanceField(ctx,compact))
  assert(rc.buildRegions(ctx,compact,border,fine?36:25,400))
  const contours=rc.allocContourSet()
  assert(rc.buildContours(ctx,compact,1.1,fine?48:64,contours,rc.Recast.RC_CONTOUR_TESS_WALL_EDGES))
  rc.freeCompactHeightfield(compact)
  const mesh=rc.allocPolyMesh()
  assert(rc.buildPolyMesh(ctx,contours,6,mesh))
  rc.freeContourSet(contours)
  const rows=[]
  for(let i=0;i<mesh.npolys();i++) {
    const row=[]
    for(let j=0;j<6;j++) {
      const v=mesh.polys(12*i+j)
      if(v===65535) break
      const n=mesh.polys(12*i+j+6)
      row.push([mesh.verts(3*v)*(2048/size),mesh.verts(3*v+2)*(2048/size),
                z0*5+Math.round(mesh.verts(3*v+1)*5/climb),n<32768?n+1:0])
    }
    rows.push(row)
  }
  rc.freePolyMesh(mesh)
  ctx.destroy()
  return rows
}

if(isMainThread) {
  const jobs=[]
  for(const id of process.argv.slice(2)) {
    for(const [x,y] of json(id+'/index.json')) {
      if(!fs.existsSync(file(id+'/'+x+'-'+y+'.mesh'))) jobs.push([+id,x,y])
    }
  }
  let done=0,total=0
  const start=Date.now()
  for(let i=0;i<Math.min(6,jobs.length);i++) {
    const worker=new Worker(new URL(import.meta.url))
    worker.on('message',n=>{
      if(n!==null) {
        total+=n
        done++
        if(done%50===0||done===jobs.length) console.log(done,jobs.length,total,'polygons',(Date.now()-start)/1000,'s')
      }
      if(n===false) process.exitCode=1
      if(done<jobs.length && jobs.next<jobs.length) worker.postMessage(jobs[jobs.next++])
      else worker.terminate()
    })
  }
  jobs.next=0
} else {
  await rc.init()
  parentPort.on('message',([id,x,y])=>{
    try {
      const rows=bake(id,x,y)
      fs.writeFileSync(file(id+'/'+x+'-'+y+'.mesh'),JSON.stringify(rows))
      parentPort.postMessage(rows.length)
    } catch(err) {
      console.error('tile failed',id,x,y,err.message)
      process.exitCode=1
      parentPort.postMessage(false)
    }
  })
  parentPort.postMessage(null)
}
