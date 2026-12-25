"""Project the public marker catalogue through native Forever zone bounds."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / '.test-deps'))
from lupa.lua51 import LuaRuntime

lua = LuaRuntime()
lua.execute('A={}; C_Map={}')
for file in ['Store.lua', 'Data/Places.lua', 'Data/FlightData.lua', 'Data/Flights.lua',
             'Data/Services.lua', 'Data/Crossings.lua', 'Data/ZoneExits.lua', 'ZoneExits.lua',
             'Places.lua', 'Services.lua']:
    lua.execute('assert(loadstring(...))("Mapperly",A)', (root / file).read_text(encoding='utf8'))

lua.execute("""
A.InitStore({})
local hbd={mapData=A.CrossingData.maps}
function hbd:GetZoneCoordinatesFromWorldInstance(east,north,instance,map)
    local b=self.mapData[map]
    if instance==b.instance then return (b.west-east)/b.width,(b.north-north)/b.height end
end
LibStub=function() return hbd end
local side,class
UnitFactionGroup=function() return side end
UnitClass=function() return class,class end
local function find(map,category,key,value)
    local hit
    for _,p in ipairs(A.PinsForMap(map)) do
        if p.category==category and p[key]==value then
            assert(not hit,'duplicate pin: '..value)
            hit=p
        end
    end
    return hit
end
local function flight(map,id) return find(map,'flight','flightNodeID',id) end
for _,faction in ipairs({'Alliance','Horde'}) do
    side,class=faction,'MAGE'
    assert(not find(1423,'inn','id',16256),'unconfirmed chapel innkeeper must not be advertised')
    local mask=side=='Alliance' and 1 or 2
    local count=0
    for id,node in pairs(A.FlightData.nodes) do
        local map=node.a.mapID
        local pin=flight(map,id)
        local allowed=node.factionMask==3 or node.factionMask==mask
        assert((pin~=nil)==allowed,side..' visibility: '..node.name)
        if pin then
            local b=hbd.mapData[map]
            assert(math.abs(b.west-pin.x*b.width-node.world.worldX)<.1)
            assert(math.abs(b.north-pin.y*b.height-node.world.worldY)<.1)
            count=count+1
        end
    end
    assert(count==(mask==1 and 35 or 34))
    assert(not flight(1450,62) and not flight(1450,63))
    class='DRUID'
    assert(flight(1450,61+mask) and not flight(1450,64-mask))
    for _,row in ipairs({
        {1447,3621,'H',21.8,52.1},{1447,240482,'A',12.4,77.2},
        {2482,243815,'AH',70.89,51.49},{2482,244512,'H',13.05,52.88},
        {2482,258380,'A',15.6,50.4},{2548,255894,'AH',78.76,54.13},
        {2548,256675,'H',58.01,45.17},{2548,257595,'A',64.64,84.11},
        {2652,252691,'AH',42.3,69.6},
    }) do
        local pin=find(row[1],'inn','id',row[2])
        assert((pin~=nil)==(row[3]:find(side:sub(1,1))~=nil),side..' inn '..row[2])
        if pin then
            assert(math.abs(pin.x*100-row[4])<.1 and math.abs(pin.y*100-row[5])<.1,pin.name)
        end
    end
end
side='Alliance'
-- A later real interaction should still be shown even if the snapshot is stale.
local chapel={map=1423,x=.718,y=.485,name='Jessica Chambers',category='inn',access='A'}
table.insert(A.db.observed,chapel)
assert(find(1423,'inn','name',chapel.name)==chapel)
table.remove(A.db.observed)
local firebrew='Innkeeper Firebrew'
-- A saved interaction in Ironforge is only 3.3 yards from the bundled inn.
table.insert(A.db.observed,{map=1455,x=.185,y=.518,name=firebrew,category='inn',access='A'})
assert(find(1455,'inn','name',firebrew).id==5111)
C_Map.GetBestMapForUnit=function() return 1455 end
C_Map.GetPlayerMapPosition=function() return {GetXY=function() return .182,.514 end} end
A.Observe('inn',firebrew)
assert(#A.db.observed==1,'revisiting from another spot must reuse the saved discovery')
A.Observe('mail','Discovered mailbox')
assert(find(1455,'mail','name','Discovered mailbox'),'different service types must stay separate')
C_Map.GetPlayerMapPosition=function() return {GetXY=function() return .21,.518 end} end
A.Observe('inn','Another inn')
assert(find(1455,'inn','name','Another inn'),'a separate inn must stay visible')
table.insert(A.db.observed,{map=1455,x=.185,y=.518,name='Manual pin',category='inn'})
assert(find(1455,'inn','name','Manual pin'),'manual pins keep their original tolerance')
A.db.observed={}
assert(find(1445,'raid','name',"Onyxia's Lair (60–60)"))
for map in pairs(A.CrossingData.maps) do
    for _,pin in ipairs(A.PlacesForMap(map)) do
        if pin.category=='raid' then
            assert(pin.name=="Onyxia's Lair (60–60)" or pin.name=='Hyjal Summit (Raid)'
                or pin.name=='The Barrow Deeps (Raid)','unexpected Forever raid: '..pin.name)
        end
    end
end
for _,row in ipairs({{2482,'Hyjal Summit',.898,.327},{2482,'The Barrow Deeps',.689,.625},
                     {1452,'The Barrow Deeps',.498,.472}}) do
    local pin=assert(find(row[1],'raid','name',row[2]..' (Raid)'))
    assert(pin.x==row[3] and pin.y==row[4])
end
""")
print('PASS: regular and class-specific flights, inn access and raid entrance pins')
