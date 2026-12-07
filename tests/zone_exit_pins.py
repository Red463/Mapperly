"""Zone markers show documented passages and prefer matching client links."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'.test-deps'))
from lupa.lua51 import LuaRuntime
lua=LuaRuntime(unpack_returned_tuples=True)
lua.execute("A={};C_Map={};LibStub=function() end;UnitFactionGroup=function() return 'Alliance' end")
for file in ['Store.lua','Data/Crossings.lua','Data/ZoneExits.lua','ZoneExits.lua','Services.lua']:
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
    assert(#A.PinsForMap(1424)==5 and count(1424,1416)==2,'Hillsbrad has two distinct Alterac routes')
    assert(count(1431,1430)==1,'Deadwind Pass has one signed exit on Duskwood')
    assert(count(1426,1432)==2 and count(2548,1433)==2,'keep distinct mountain passes')
    local ravenholdt=false
    for _,p in ipairs(A.PinsForMap(1424)) do
        if p.target==1416 and p.description and p.description:find('Ravenholdt Manor',1,true) then
            ravenholdt=math.abs(p.x-.755)<.001 and math.abs(p.y-.246)<.001
        end
    end
    assert(ravenholdt,'Ravenholdt needs its own labeled eastern approach')
    local p=pins[1]
    C_Map.GetMapLinksForMap=function() return {{position={GetXY=function() return p.x,p.y end},linkedUiMapID=p.target,name='Client exit'}} end
    local merged=A.PinsForMap(map);assert(#merged==#pins and merged[1].name=='Client exit')
    local function native(x,y,target)
        return {position={GetXY=function() return x,y end},linkedUiMapID=target,name='Native crossing'}
    end
    -- A client link just across the Westfall bridge is the same approach.
    local west={x=.075,y=.642}
    C_Map.GetMapLinksForMap=function() return {
        native(west.x,west.y,1436),native(west.x+.00001,west.y,1436),native(west.x,west.y,55555)
    } end
    assert(count(1431,1436)==1 and count(1431,55555)==1,'merge native duplicates at either representation without merging destinations')
    C_Map.GetMapLinksForMap=function() return {
        native(.754,.246,1416),native(.755,.246,1416),native(.4,.8,1416),native(.2,.3,1424)
    } end
    assert(count(1424,1416)==3 and count(1424,1424)==0,'keep a separate client passage and ignore same-zone links')
    for _,pin in ipairs(A.PinsForMap(1424)) do
        if pin.description=='Ravenholdt Manor' then
            assert(pin.x==.755 and pin.name=='Native crossing','closest client link keeps the passage label')
        end
    end
    C_Map.GetMapLinksForMap=function() return {} end
    for id in pairs(A.CrossingData.maps) do
        for _,pin in ipairs(A.PinsForMap(id)) do assert(pin.target~=id and A.ValidPin(pin)) end
    end
    assert(#A.PinsForMap(947)==0 and #A.PinsForMap(999999)==0)
""")
print('PASS: real zone crossings, local coordinates, native-link deduplication, no same-zone or invented overview exits')
