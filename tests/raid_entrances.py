"""Exercise raid and dungeon layers on the same doorway and on overviews."""
from pathlib import Path
import runpy

lua = runpy.run_path(str(Path(__file__).with_name('run.py')))['lua']
lua.execute("""
A.InitStore({})
InCombatLockdown=function() return false end
local map=1428
A.map.GetMapID=function() return map end
C_Map.GetMapInfo=function(id) return {mapID=id,mapType=(id==1414 or id==1415) and 2 or 3,name='Test'} end
local hbd={mapData={
    [1414]={instance=1,west=6000,north=12000,width=14000,height=22000},
    [1415]={instance=0,west=6000,north=6000,width=14000,height=22000},
}}
for id,b in pairs(A.CrossingData.maps) do hbd.mapData[id]=b end
function hbd:GetWorldCoordinatesFromZone(x,y,id)
    local b=self.mapData[id]
    return b.west-x*b.width,b.north-y*b.height,b.instance
end
function hbd:GetZoneCoordinatesFromWorldInstance(east,north,instance,id)
    local b=self.mapData[id]
    if b and instance==b.instance then return (b.west-east)/b.width,(b.north-north)/b.height end
end
LibStub=function() return hbd end
function MapperlyMapPinMixin:SetHitRectInsets(left,right)
    self.left,self.right=left,right
end
local function find(category,part)
    for _,p in ipairs(A.pinPool) do
        if p.data.category==category and p.data.name:find(part,1,true) then return p end
    end
end
local function toggle(control,on)
    control:SetChecked(on)
    control:GetScript('OnClick')(control)
end
A.map:Show()
A.RefreshPins()
A.RefreshFilterPanel()
local controls=A.settingsControls
assert(A.filterWindow.rows.raid.count:GetText()=='0','Blackrock has no live Forever raid')
local spire=assert(find('dungeon','Lower Blackrock Spire'))
assert(spire==find('dungeon','Upper Blackrock Spire') and not spire.data.sharedEntrance and not spire.splitEntrance)
assert(not find('raid','') and not find('dungeon','Molten Core') and not find('dungeon','Blackwing'))
local function checkTooltip(pin,title,expected)
    local rows={}
    GameTooltip.AddDoubleLine=function(_,left,right) rows[#rows+1]=left..' '..right end
    pin:OnMouseEnter()
    assert(GameTooltip:GetText()==title,GameTooltip:GetText())
    assert(table.concat(rows,', ')==expected,table.concat(rows,', '))
    pin:OnMouseLeave()
end
checkTooltip(spire,'Dungeons','Lower Blackrock Spire 55–60, Upper Blackrock Spire 59–60')
map=1444;A.RefreshPins()
local dire=assert(find('dungeon','Dire Maul - East'))
checkTooltip(dire,'Dire Maul','East 54–60, West 56–60, North 56–60')
assert(dire.data.name:find('Dire Maul - North',1,true),'keep the full navigation label')
map=1428;A.RefreshPins()
-- Exercise shared doorway layout with a synthetic live raid and an
-- unknown future raid at the same location as the Spire dungeons.
local shared
for _,row in ipairs(A.MapPlaces.instances) do
    if row[4][1][1]==229 then shared=row[4] end
end
table.insert(shared,{249,"Onyxia's Lair",true,60,60})
table.insert(shared,{99999,"Future raid",true})
A.RefreshPins()
A.RefreshFilterPanel()
assert(A.filterWindow.rows.raid.count:GetText()=='1')
assert(A.settingsLayerIcons.raid.texture:find('Small',1,true))
local d=assert(find('dungeon','Lower Blackrock Spire'))
local r=assert(find('raid','Onyxia'))
assert(r.data.name=="Onyxia's Lair (60–60)",'inactive raid leaked into a shared tooltip')
checkTooltip(r,r.data.name,'')
checkTooltip(d,'Dungeons','Lower Blackrock Spire 55–60, Upper Blackrock Spire 59–60')
assert(d.data.x==r.data.x and d.data.y==r.data.y)
assert(r.icon.texture:sub(-4)=='Raid' and d.icon.texture:sub(-7)=='Dungeon')
assert(d.left==-9 and d.right==9 and r.left==9 and r.right==-9)
assert(d.icon.point[4]==-9 and r.icon.point[4]==9)
toggle(A.filterWindow.rows.raid,false)
assert(not find('raid','Onyxia') and not controls.raid:GetChecked())
local single=assert(find('dungeon','Upper Blackrock Spire'))
assert(not single.splitEntrance)
r:OnAcquired(single.data)
assert(r.left==0 and r.right==0 and r.icon.all==r,'pooled marker retained shared offset')
toggle(controls.raid,true)
toggle(controls.dungeon,false)
assert(not find('dungeon','Spire') and not find('raid','Onyxia').splitEntrance)
table.remove(shared);table.remove(shared)
map=1415;A.RefreshPins()
A.RefreshFilterPanel()
assert(not find('raid','') and A.filterWindow.rows.raid.count:GetText()=='0',
    "Eastern Kingdoms must hide Molten Core, Blackwing Lair and Zul'Gurub")
map=1414;A.RefreshPins()
A.RefreshFilterPanel()
assert(A.filterWindow.rows.raid.count:GetText()=='4','only the four live outdoor doors on Kalimdor')
assert(find('raid','Hyjal Summit') and find('raid','Onyxia'))
local doors=0
for _,p in ipairs(A.pinPool) do
    if p.data.name=='The Barrow Deeps (Raid)' then doors=doors+1 end
end
assert(doors==2,'both outdoor doors should project to Kalimdor')
toggle(controls.continent_raid,false)
assert(not find('raid','Hyjal Summit') and not find('raid','Onyxia'))
A.InitStore(A.db)
assert(A.db.filters.raid and not A.db.filters.dungeon)
assert(not A.db.continentFilters.raid and A.db.continentFilters.dungeon)
map=2482;A.RefreshPins()
assert(find('raid','Hyjal Summit') and find('raid','Barrow Deeps'))
""")
print('PASS: live raid roster, independent filters, shared doorway, pin reuse and raid overviews')
