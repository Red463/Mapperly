// Join only overlapping tile edges at a walkable height, then remove tiny
// disconnected fragments. Two passes keep memory bounded per continent.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import { deflateSync } from 'node:zlib'

const root=new URL('../',import.meta.url)
const src=new URL('output/world-build/',root)
const read=name=>JSON.parse(fs.readFileSync(new URL(name,src)))
const units=2048
const labels={East:[0],West:[1],Islands:[30,489,529,2991,2997]}
const directions=[0,1,-1,64,-64]

function assemble(instance,emit) {
  const tiles=new Map()
  const load=t=>read(instance+'/'+t.x+'-'+t.y+'.mesh')
  let count=0
  for(const [x,y] of read(instance+'/index.json')) {
    const id=x+y*64
    const tile={x,y,id,base:count,ports:[[],[],[],[],[]],cuts:new Map()}
    const rows=load(tile)
    assert(rows.length<65536)
    count+=rows.length
    tiles.set(id,tile)
    tile.ids=new Uint16Array(rows.length+1)
    for(let i=0;i<rows.length;i++) {
      const row=rows[i]
      for(let j=0;j<row.length;j++) {
        const a=row[j],b=row[(j+1)%row.length]
        if(a[3]) continue
        const dir=a[0]===b[0]?(a[0]===units?1:a[0]===0?2:0):
          a[1]===b[1]?(a[1]===units?3:a[1]===0?4:0):0
        if(!dir) continue
        const axis=dir<3?1:0
        tile.ports[dir].push({i:i+1,j,dir,a:a[axis],b:b[axis],z:a[2],h:b[2]})
      }
    }
  }
  const parent=new Int32Array(count+1).fill(-1)
  function leader(i) {
    let r=i
    while(parent[r]>0) r=parent[r]
    while(i!==r) {const next=parent[i];parent[i]=r;i=next}
    return r
  }
  function join(i,j) {
    let a=leader(i),b=leader(j)
    if(a===b) return
    if(parent[a]>parent[b]) [a,b]=[b,a]
    parent[a]+=parent[b]
    parent[b]=a
  }
  function height(e,x) {return e.z+(e.h-e.z)*(x-e.a)/(e.b-e.a)}
  function cuts(t,e) {
    const key=e.i*8+e.j
    if(!t.cuts.has(key)) t.cuts.set(key,[])
    return t.cuts.get(key)
  }
  let seams=0
  for(const t of tiles.values()) {
    const rows=load(t)
    for(let i=0;i<rows.length;i++) {
      for(const [,,,n] of rows[i]) if(n) {
        assert(n<=rows.length)
        join(t.base+i+1,t.base+n)
      }
    }
    for(const dir of [1,3]) {
      const other=tiles.get(t.id+directions[dir])
      if(!other) continue
      for(const a of t.ports[dir]) for(const b of other.ports[dir+1]) {
        if((a.b-a.a)*(b.b-b.a)>=0) continue
        const lo=Math.max(Math.min(a.a,a.b),Math.min(b.a,b.b))
        const hi=Math.min(Math.max(a.a,a.b),Math.max(b.a,b.b))
        if(hi-lo<2 || [lo,hi].some(x=>Math.abs(height(a,x)-height(b,x))>5)) continue
        const ca=cuts(t,a),cb=cuts(other,b)
        if([ca,cb].some(list=>list.some(c=>c.lo<hi&&c.hi>lo))) continue
        ca.push({lo,hi,edge:a,to:b.i})
        cb.push({lo,hi,edge:b,to:a.i})
        join(t.base+a.i,other.base+b.i)
        seams++
      }
    }
  }
  const regions=new Map()
  let kept=0
  for(const t of tiles.values()) {
    let id=0
    for(let i=1;i<t.ids.length;i++) {
      const r=leader(t.base+i)
      if(parent[r]>-12) continue
      if(!regions.has(r)) regions.set(r,regions.size+1)
      t.ids[i]=++id
    }
    kept+=id
  }
  assert(regions.size<65536)
  // Floor selection can favour connected streets over a coincident piece
  // of buried terrain or a detached roof. One letter per component.
  emit(instance,-1,[...regions.keys()].map(r=>String.fromCharCode(65+Math.floor(Math.log2(-parent[r])))).join(''))
  for(const t of tiles.values()) {
    const rows=load(t), keptRows=[]
    for(let i=1;i<=rows.length;i++) {
      if(!t.ids[i]) continue
      const row=rows[i-1],edges=[]
      for(let j=0;j<row.length;j++) {
        const [x,y,z,n]=row[j]
        const list=t.cuts.get(i*8+j)
        if(!list?.length) {
          edges.push([x,y,z,t.ids[n],0])
          continue
        }
        const e=list[0].edge,forward=e.b>e.a
        const other=tiles.get(t.id+directions[e.dir])
        const emitEdge=(u,id)=>edges.push([e.dir<3?x:u,e.dir<3?u:y,Math.round(height(e,u)),id,e.dir])
        let current=e.a
        for(const c of list.sort((a,b)=>forward?a.lo-b.lo:b.hi-a.hi)) {
          const begin=forward?c.lo:c.hi
          if(begin!==current) emitEdge(current,0)
          assert(other.ids[c.to])
          emitEdge(begin,other.ids[c.to])
          current=forward?c.hi:c.lo
        }
        if(current!==e.b) emitEdge(current,0)
      }
      const center=[0,1,2].map(k=>Math.round(row.reduce((v,p)=>v+p[k],0)/row.length))
      keptRows.push([center,regions.get(leader(t.base+i)),edges])
    }
    if(keptRows.length) emit(instance,t.id,encode(keptRows))
  }
  console.log(instance,tiles.size,'tiles',kept,'of',count,'polygons',regions.size,'components',seams,'seams')
}

function encode(rows) {
  const cells=Array.from({length:256},()=>[])
  const tableSize=2+3*(257+rows.length+1)
  let bytes=tableSize
  rows.forEach(([center,region,edges],i)=>{
    bytes+=8+9*edges.length
    const range=k=>edges.map(v=>Math.min(15,Math.floor(v[k]/128)))
    const xs=range(0),ys=range(1)
    for(let y=Math.min(...ys);y<=Math.max(...ys);y++)
      for(let x=Math.min(...xs);x<=Math.max(...xs);x++) {
        cells[y*16+x].push(i+1)
        bytes+=2
      }
  })
  const data=Buffer.alloc(bytes)
  data.writeUInt16LE(rows.length)
  let header=2,pos=tableSize
  const offset=()=>{header=data.writeUIntLE(pos,header,3)}
  const word=v=>{pos=data.writeUInt16LE(v,pos)}
  const point=(x,y,z)=>{word(x);word(y);word(z+32768)}
  for(const cell of cells) {
    offset()
    cell.forEach(word)
  }
  offset()
  for(const [center,region,edges] of rows) {
    offset()
    point(...center)
    word(region)
    for(const [x,y,z,n,dir] of edges) {
      point(x,y,z)
      word(n)
      data[pos++]=dir
    }
  }
  offset()
  assert(pos===bytes && header===tableSize)
  return deflateSync(data,{level:6}).toString('base64')
}

for(const name of process.argv.slice(2)) {
  const pack='Mapperly_Mesh_'+name
  const folder=new URL(pack+'/',root)
  fs.mkdirSync(folder,{recursive:true})
  const toc=['## Interface: 16001','## Title: Mapperly 3D - '+name,'## LoadOnDemand: 1',
    '## Dependencies: Mapperly','## Notes: Walking geometry for Mapperly, loaded as needed.','## Version: 1.0.0']
  let chunk='',seq=0
  function flush() {
    const path='Tiles'+(++seq)+'.lua'
    fs.writeFileSync(new URL(path,folder),'local _,pack=...\n'+chunk)
    toc.push(path)
    chunk=''
  }
  for(const instance of labels[name]) assemble(instance,(map,tile,data)=>{
    chunk+='pack['+(tile<0?-1-map:map*4096+tile)+']="'+data+'"\n'
    if(chunk.length>900000) flush()
  })
  flush()
  fs.writeFileSync(new URL('Register.lua',folder),'local name,pack=...\nMapperly_RegisterWalkingMesh(name,1,pack)\n')
  fs.writeFileSync(new URL(pack+'.toc',folder),[...toc,'Register.lua',''].join('\n'))
}
