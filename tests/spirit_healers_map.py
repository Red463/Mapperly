"""Exercise spirit healer locations through the normal map pins and settings."""
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
lua = runpy.run_path(str(ROOT / 'tests/run.py'))['lua']
lua.execute(r'''
assert(A.SpiritHealerData and #A.SpiritHealerData.locations==84,'TOC must load the bundled spirit healer catalogue')
local fresh=A.InitStore({})
assert(fresh.filters.spirithealer==true and fresh.continentFilters.spirithealer==false,'first install must show zone healers with overview opt-in')
assert(A.settingsControls.spirithealer and A.settingsControls.continent_spirithealer,'settings must expose both healer toggles')
local show=A.settingsControls.spirithealer
local overview=A.settingsControls.continent_spirithealer
local row=show:GetParent()
local card=row:GetParent()
assert(-row.point[5]+row:GetHeight()<=card:GetHeight(),'last layer row must fit its card')
assert(-card.point[5]+card:GetHeight()<A.settingsWindow:GetHeight()-34,'layer card must clear footer actions')
local mapping={mapData={}}
for id,b in pairs(A.CrossingData.maps) do mapping.mapData[id]=b end
-- Synthetic continent bounds encompass both Riverglades and other EK spawns.
mapping.mapData[9000]={west=5000,north=5000,width=20000,height=25000,instance=0}
function mapping:GetWorldCoordinatesFromZone(x,y,map)
 local b=self.mapData[map];if not b then return end
 return b.west-x*b.width,b.north-y*b.height,b.instance
end
function mapping:GetZoneCoordinatesFromWorldInstance(east,north,instance,map)
 local b=self.mapData[map];if not b or instance~=b.instance then return end
 local x,y=(b.west-east)/b.width,(b.north-north)/b.height
 if x>=0 and x<=1 and y>=0 and y<=1 then return x,y end
end
local oldLib,oldInfo,oldMap,oldSide=LibStub,C_Map.GetMapInfo,A.map.GetMapID,UnitFactionGroup
LibStub=function() return mapping end
C_Map.GetMapInfo=function(id) return {mapID=id,name='Test map',mapType=id==9000 and 2 or 3} end
local current=2548
A.map.GetMapID=function() return current end
local function healers()
 local list={};for _,p in ipairs(A.pinPool) do if p.data.category=='spirithealer' then list[#list+1]=p end end
 return list
end
A.RefreshPins()
local pins=healers();assert(#pins>=2,'Riverglades must show both distinct bundled healers')
local zoneCount=#pins
local exact,second=false,false
for _,pin in ipairs(pins) do
 assert(pin.icon.texture:sub(-12)=='SpiritHealer' and pin.icon.texture:find('Small',1,true),'healers must use the approved marker')
 if math.abs(pin.data.x-.75978654623032)<1e-12 then exact=true;assert(math.abs(pin.data.y-.54541665315628)<1e-12) end
 if pin.data.x==.6203 and pin.data.y==.8362 then second=true end
end
assert(exact and second,'preserve both Riverglades observations, including exact release coordinates')
current=2521;A.RefreshPins()
local zephras=0
for _,pin in ipairs(healers()) do
 if pin.data.x==.4667 and pin.data.y==.4133 then zephras=zephras+1 end
end
assert(zephras==1,'the additional Zephras Isle interaction must appear once')
current=2548;A.RefreshPins()
show:SetChecked(false);show:GetScript('OnClick')(show)
assert(#healers()==0 and not A.db.filters.spirithealer,'Show toggle must immediately hide healers')
A.InitStore(A.db);assert(not A.db.filters.spirithealer,'hide preference must survive initialization')
show:SetChecked(true);show:GetScript('OnClick')(show)
UnitFactionGroup=function() return 'Horde' end
A.RefreshPins();assert(#healers()==zoneCount,'unknown release eligibility must not infer faction restrictions')
current=9000;A.RefreshPins();assert(#healers()==0,'overview must hide healers by default')
overview:SetChecked(true);overview:GetScript('OnClick')(overview)
assert(#healers()>2,'continent opt-in must project bundled world and map-local positions')
local count=#healers();A.InitStore(A.db);A.SyncSettings()
assert(overview:GetChecked() and A.db.continentFilters.spirithealer,'continent preference must persist')
show:SetChecked(false);show:GetScript('OnClick')(show);assert(#healers()==0,'Show still governs overview visibility')
show:SetChecked(true);show:GetScript('OnClick')(show);assert(#healers()==count)
-- Direct observed positions work without HBD; missing geometry can recover.
LibStub=function() return nil end
assert(#A.SpiritHealerPinsForMap(2548)==2,'same-map coordinates should not require projection')
assert(#A.SpiritHealerPinsForMap(9000)==0)
LibStub=function() return mapping end
assert(#A.SpiritHealerPinsForMap(9000)==count,'retry projection after mapping becomes available')
local zone=A.SpiritHealerPinsForMap(1431)
assert(#zone>0,'snapshot world coordinates must project onto Duskwood')
for _,p in ipairs(zone) do assert(A.ValidPin(p) and p.category=='spirithealer') end
LibStub,C_Map.GetMapInfo,A.map.GetMapID,UnitFactionGroup=oldLib,oldInfo,oldMap,oldSide
''')
print('PASS: spirit healer catalogue, projection, native markers, settings layout and persistent toggles')
