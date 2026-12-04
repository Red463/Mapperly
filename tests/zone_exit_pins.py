"""Zone markers reuse cross-zone endpoints and prefer matching client links."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'.test-deps'))
from lupa.lua51 import LuaRuntime
lua=LuaRuntime(unpack_returned_tuples=True)
lua.execute("A={};C_Map={};LibStub=function() end;UnitFactionGroup=function() return 'Alliance' end")
for file in ['Store.lua','Data/Crossings.lua','ZoneExits.lua','Services.lua']:
    lua.execute('assert(loadstring(...))("Mapperly",A)',(root/file).read_text(encoding='utf-8-sig'))
lua.execute("""
    A.InitStore({});A.PlacesForMap=function() return {} end
    local map=1431
    local pins=A.PinsForMap(map)
    assert(#pins>0,'Duskwood needs exits even when the client supplies no links')
    local function count(map,target)
        local n=0
        for _,p in ipairs(A.PinsForMap(map)) do if p.target==target then n=n+1 end end
        return n
    end
    assert(count(1431,1436)==1 and count(1436,1431)==1,'one Westfall bridge must have one pin on either side')
    assert(count(1431,1430)==3,'keep distinct Deadwind Pass approaches')
    for _,p in ipairs(pins) do
        assert(A.ValidPin(p) and p.map==map and p.category=='border' and p.target~=map)
        assert(p.name:find(A.CrossingData.maps[p.target].name,1,true))
        local found=false
        for _,entry in ipairs(A.CrossingData.edges) do
            for _,side in ipairs({'a','b'}) do
                local here=entry[side];local there=entry[side=='a' and 'b' or 'a']
                if here.mapID==p.map and there.mapID==p.target and here.x==p.x and here.y==p.y then found=true end
            end
        end
        assert(found,'pin must match the local endpoint of an actual crossing')
    end
    local p=pins[1]
    C_Map.GetMapLinksForMap=function() return {{position={GetXY=function() return p.x,p.y end},linkedUiMapID=p.target,name='Client exit'}} end
    local merged=A.PinsForMap(map);assert(#merged==#pins and merged[1].name=='Client exit')
    local function native(x,y,target)
        return {position={GetXY=function() return x,y end},linkedUiMapID=target,name='Native crossing'}
    end
    local west=A.CrossingData.edges[38].a
    C_Map.GetMapLinksForMap=function() return {
        native(west.x,west.y,1436),native(west.x+.00001,west.y,1436),native(west.x,west.y,55555)
    } end
    assert(count(1431,1436)==1 and count(1431,55555)==1,'merge native duplicates at either representation without merging destinations')
    C_Map.GetMapLinksForMap=function() return {} end
    for id in pairs(A.CrossingData.maps) do
        for _,pin in ipairs(A.PinsForMap(id)) do assert(pin.target~=id and A.ValidPin(pin)) end
    end
    assert(#A.PinsForMap(947)==0 and #A.PinsForMap(999999)==0)
""")
print('PASS: real zone crossings, local coordinates, native-link deduplication, no same-zone or invented overview exits')
