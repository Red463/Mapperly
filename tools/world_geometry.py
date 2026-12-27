"""Read the verified Forever snapshot into reusable terrain and collision inputs."""
from pathlib import Path
import json
import math
import struct
from collections import defaultdict, Counter
from functools import lru_cache

from bridge_geometry import LocalCasc, T, chunks, collision_triangles, group_header, quaternion, rotate

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / 'output'
OUT = ROOT / 'output/world-build'
ORIGIN = 32*T
ZONES = [z for z in json.loads((ROOT/'tools/roads/zones.json').read_bytes())['zones'] if z['type'] >= 3]


def terrain(blob):
    """256 groups of 145 native heights, 64 hole bits and 64 liquid levels."""
    grid = bytearray(256*844)
    count = 0
    for tag, base, end in chunks(blob):
        if tag == 'MCNK':
            flags,x,y = struct.unpack_from('<3I',blob,base)
            offset = (y*16+x)*844
            height = struct.unpack_from('<f',blob,base+112)[0]
            values = next(struct.unpack_from('<145f',blob,a) for name,a,b in chunks(blob,base+128,end) if name=='MCVT')
            if flags & 65536:
                holes = struct.unpack_from('<Q',blob,base+20)[0]
            else:
                low = struct.unpack_from('<H',blob,base+60)[0]
                holes = sum(1<<i for i in range(64) if low & (1<<((i//16)*4+i%8//2))) if low else 0
            struct.pack_into('<145fQ',grid,offset,*(height+v for v in values),holes)
            count += 1
        elif tag == 'MH2O':
            for ci in range(256):
                off,layers,_ = struct.unpack_from('<3I',blob,base+ci*12)
                for layer in range(layers):
                    _,_,low,high,x,y,w,h,bits,_ = struct.unpack_from('<HHff4BII',blob,base+off+24*layer)
                    for j in range(h):
                        for i in range(w):
                            k = j*w+i
                            if bits and not blob[base+bits+k//8] & (1<<(k%8)):
                                continue
                            at = ci*844+588+4*((y+j)*8+x+i)
                            struct.pack_into('<f',grid,at,max(high+4096,struct.unpack_from('<f',grid,at)[0]))
    if count!=256:
        raise ValueError('incomplete terrain')
    return grid


def bounds(zone):
    return [(x,y) for x in range(int((ORIGIN-zone['west'])//T),int((ORIGIN-zone['east'])//T)+1)
            for y in range(int((ORIGIN-zone['north'])//T),int((ORIGIN-zone['south'])//T)+1)]


def export():
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'models').mkdir(exist_ok=True)
    casc = LocalCasc(SOURCE/'forever-datamine-70959')
    errors = Counter()

    def save(name,verts,idx):
        if not idx:
            return
        raw = struct.pack('<I',len(verts)//12)+verts+idx
        (OUT/'models'/name).write_bytes(raw)
        return name

    @lru_cache(None)
    def model(fid):
        try:
            blob=casc.read_fdid(fid)
            base=blob.index(b'MD20')
            n,i,m,v=struct.unpack_from('<4I',blob,base+216)
            if not n or not m:
                return
            assert n%3==0 and base+i+n*2<=len(blob) and base+v+m*12<=len(blob)
            return save(f'm{fid}',blob[base+v:base+v+m*12],blob[base+i:base+i+n*2])
        except (FileNotFoundError,KeyError,ValueError) as e:
            errors['m2 '+type(e).__name__]+=1

    @lru_cache(None)
    def building(fid):
        result=[]
        try:
            data=casc.read_fdid(fid)
            root={t:data[a:b] for t,a,b in chunks(data)}
            count=struct.unpack_from('<I',root['MOHD'],4)[0]
            for group in struct.unpack_from(f'<{count}I',root['GFID']):
                blob=casc.read_fdid(group)
                start,end,_,_=group_header(blob,root.get('MOGN',b''))
                parts={t:blob[a:b] for t,a,b in chunks(blob,start,end)}
                idx=b''.join(struct.pack('<3H',*vertices) for _,vertices,_ in collision_triangles(parts))
                key=save(f'g{group}',parts.get('MOVT',b''),idx)
                if key:
                    result.append((key,None))
            if root.get('MODS') and root.get('MODI'):
                first,size=struct.unpack_from('<II',root['MODS'],20)
                for n in range(first,first+size):
                    entry=struct.unpack_from('<I8f',root['MODD'],n*40)
                    key=model(struct.unpack_from('<I',root['MODI'],(entry[0]&0xffffff)*4)[0])
                    if key:
                        result.append((key,entry))
        except (FileNotFoundError,KeyError,ValueError) as e:
            errors['wmo '+type(e).__name__]+=1
        return result

    for instance in (30,489,529,2991,2997,0,1):
        folder=OUT/str(instance)
        folder.mkdir(exist_ok=True)
        zones=[z for z in ZONES if z['terrainMap']==instance]
        wdt=casc.read_fdid(zones[0]['wdt'])
        maid=next(wdt[a:b] for t,a,b in chunks(wdt) if t=='MAID')
        wanted={tile for z in zones for tile in bounds(z)}
        available=set()
        for x,y in sorted(wanted):
            fid=struct.unpack_from('<I',maid,(y*64+x)*32)[0]
            if not fid:
                continue
            path=folder/f'{x}-{y}.adt'
            try:
                if not path.exists():
                    path.write_bytes(terrain(casc.read_fdid(fid)))
                available.add((x,y))
            except (FileNotFoundError,KeyError,ValueError) as e:
                errors['adt '+type(e).__name__]+=1
        print(instance,len(available),'terrain tiles',flush=True)
        places=json.loads((SOURCE/f'bridges-and-crossings-70959/map-{instance}.json').read_bytes())['placements']
        tiles=defaultdict(list)
        for p in places:
            x,z,y=p['pos']
            wmo=p['kind']=='wmo'
            if wmo:
                a,_,b,c,_,d=p['bounds']
            else:
                a,b,c,d=x-96,y-96,x+96,y+96
            span=[(i,j) for i in range(math.floor((a-8)/T),math.floor((c+8)/T)+1)
                  for j in range(math.floor((b-8)/T),math.floor((d+8)/T)+1) if (i,j) in available]
            if not span:
                continue
            keys=building(p['fdid']) if wmo else [(model(p['fdid']),None)]
            if not keys or not keys[0][0]:
                continue
            scale=p['scale']/1024 if not wmo or p['flags']&4 else 1
            # Store the transform, not a second copy of the model per placement.
            for key,embed in keys:
                def transform(v):
                    if embed:
                        v=[u*embed[8] for u in quaternion(v,embed[4:8])]
                    u,v,w=rotate(v,p['rot'])
                    return [v*scale,w*scale,u*scale]
                center=[x,z,y]
                if embed:
                    u,v,w=rotate(embed[1:4],p['rot'])
                    center=[x+scale*v,z+scale*w,y+scale*u]
                item=[key,*center,*transform([1,0,0]),*transform([0,1,0]),*transform([0,0,1])]
                for i,j in span:
                    if embed and (abs(center[0]-(i+.5)*T)>T/2+96 or abs(center[2]-(j+.5)*T)>T/2+96):
                        continue
                    tiles[i,j].append(item)
        for x,y in sorted(available):
            (folder/f'{x}-{y}.json').write_text(json.dumps(tiles[x,y],separators=(',',':')))
        (folder/'index.json').write_text(json.dumps(sorted(available)))
        print(instance,'ready',len(available),errors,flush=True)
    (OUT/'errors.json').write_text(json.dumps(errors))


if __name__=='__main__':
    export()
