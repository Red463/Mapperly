"""Audit both ends of every bundled routing edge against the actual map pins."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import csv
import math
import sys

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'.test-deps'))
from lupa.lua51 import LuaRuntime

lua=LuaRuntime(unpack_returned_tuples=True)
lua.execute("A={};C_Map={};LibStub=function() end;UnitFactionGroup=function() return 'Alliance' end")
for name in ('Store','Data/Crossings','Data/Structures','ZoneExits','Services'):
    lua.execute('assert(loadstring(...))("Mapperly",A)',(root/(name+'.lua')).read_text(encoding='utf-8-sig'))
A=lua.globals().A
lua.execute("A.InitStore({});A.PlacesForMap=function() return {} end")
d=A.CrossingData
edges=list(d.edges.values())
maps=dict(d.maps.items())
assert len({e.id for e in edges})==len(edges)
def dist(a,b):
    assert a.mapID==b.mapID
    m=maps[a.mapID]
    return math.hypot((a.x-b.x)*m.width,(a.y-b.y)*m.height)
def key(p): return (p.map,p.target,p.x,p.y)
def name(i): return maps[i].name
representatives={}
actual={}
for m in sorted(maps):
    pins=list(A.PinsForMap(m).values())
    actual[m]=set(map(key,pins))
    assert len(actual[m])==len(pins)
    groups=list(A.ZoneExits.Groups(m).values())
    assert {key(g.pin) for g in groups}==actual[m]
    for g in groups:
        for member in [g,*list(g.alternatives.values() if g.alternatives else [])]:
            assert (m,member.edge.id) not in representatives
            assert g.pin.target==member.there.mapID and key(g.pin) in actual[m]
            representatives[m,member.edge.id]=g

rows=[];pairs=defaultdict(list);merged=set()
for e in sorted(edges,key=lambda e:e.id):
    if e.structure: assert A.StructureData.corridors[e.structure] is not None
    for side,here,there in [('a',e.a,e.b),('b',e.b,e.a)]:
        assert here.mapID in maps and all(math.isfinite(x) and 0<=x<=1 for x in [here.x,here.y])
        g=representatives.get((here.mapID,e.id))
        if here.mapID==there.mapID:
            assert g is None
            result='within zone';rep='';offset=''
        else:
            assert g and g.there.mapID==there.mapID
            assert representatives[there.mapID,e.id].edge.id==g.edge.id
            rep=g.edge.id;offset=round(dist(here,g.here),2)
            result='own marker' if rep==e.id else 'shared marker'
            if rep!=e.id:
                assert e.source=='road-boundary' and g.edge.structure and offset<=65
                merged.add((e.id,rep))
        rows.append([e.id,side,here.mapID,name(here.mapID),there.mapID,name(there.mapID),
                     f'{100*here.x:.4f}',f'{100*here.y:.4f}',e.source,result,rep,offset])
    if e.a.mapID!=e.b.mapID:
        a,b=sorted([e.a,e.b],key=lambda x:x.mapID)
        pairs[a.mapID,b.mapID].append((a,b,e.id))

# Each of these road approaches overlaps a structure at BOTH ends. Re-review
# this inventory if new crossing data changes any of these associations.
assert merged=={(3,123),(26,146),(34,139),(36,145),(38,129)},merged
assert len(rows)==2*len(edges)
out=root/'output/zone-exit-audit'
out.mkdir(parents=True,exist_ok=True)
def write(file,headers,records):
    with (out/file).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(headers);w.writerows(records)
write('endpoints.csv',['edge','end','map_id','map','other_map_id','other_map','x_percent','y_percent',
      'source','display_decision','representative_edge','offset_yards'],rows)
checks=[]
for (m,n),items in sorted(pairs.items()):
    for (a,b,i),(x,y,j) in combinations(items,2):
        same=representatives[m,i].edge.id==representatives[m,j].edge.id
        checks.append([name(m),name(n),i,j,round(dist(a,x),2),round(dist(b,y),2),'shared' if same else 'separate'])
write('pair-comparisons.csv',['map_a','map_b','edge_1','edge_2','yards_at_a','yards_at_b','display'],checks)
write('maps.csv',['map_id','map','exit_markers'],[(m,name(m),len(actual[m])) for m in sorted(maps)])
counts=Counter(row[9] for row in rows)
print(f'{len(edges)} routing edges; {len(rows)} endpoints; {len(maps)} maps; {len(pairs)} connected map pairs')
print(f'{len(checks)} same-destination pair comparisons; {len(merged)} merged pairs; {counts}')
print(f'{sum(map(len,actual.values()))} map markers on {sum(bool(v) for v in actual.values())} maps')
