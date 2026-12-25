"""Exercise live NPC event capture, storage, routing, and fallback in Lua 5.1."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.test-deps'))
from lupa.lua51 import LuaRuntime

lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute("""
A={}; SlashCmdList={}
events={registered={}}
function events:RegisterEvent(event) self.registered[event]=true end
function events:SetScript(k,f) self[k]=f end
CreateFrame=function() return events end
""")
for module in ('Store', 'NPCSightings', 'TravelNetwork', 'QuestNavigation', 'NearbyServices', 'Services', 'Core'):
    lua.execute('assert(loadstring(...))("Mapperly", A)', (ROOT/(module+'.lua')).read_text(encoding='utf8'))
lua.execute("""
local N=A.NPCSightings
A.CrossingData={version=1,maps={[1]={name='Zone',west=1000,north=2000,width=1000,height=2000,instance=0}}}
local player={mapID=1,x=.6,y=.55}
A.Journey={PlayerPosition=function()return player end}
local who='Creature-0-123-0-9-42-0000000042'
local combat=false
InCombatLockdown=function()return combat end
UnitFactionGroup=function()return 'Alliance' end
UnitClass=function()return 'Mage','MAGE',8 end
UnitGUID=function(unit) assert(unit~='target');if unit=='npc' then return who end end
UnitName=function()return 'Test' end
C_Map={GetBestMapForUnit=function()return 1 end,
 GetPlayerMapPosition=function() return {GetXY=function() return player.x,player.y end} end}
A.UpdateWayCommand=function()end;A.AttachMap=function()end;A.Refresh=function()end
A.BundledServices={{id=42,name='Test',instance=0,x=950,y=390,access='A',category='inn'}}
A.ServiceDirectory={[0]={
 {id=42,name='Test',x=950,y=390,access='A',category='vendor',repairs=true},
 {id=42,name='Test',x=950,y=500,access='A',category='vendor'}}}
A.QuestLocationData={version=1,quests={[21]={{kind='turnin',npcID=42,label='Test',worldX=390,worldY=950,instance=0}}}}
local hbd={mapData={[1]={}},GetZoneCoordinatesFromWorldInstance=function(_,x,y) return (1000-x)/1000,(2000-y)/2000 end}
LibStub=function() return hbd end
local function fire(event,...)
 assert(events.registered[event],event)
 events:OnEvent(event,...)
end
MapperlyDB={recordNPCs='old',npcSightings={[42]={true,{}},bad='bad'}}
fire('ADDON_LOADED','Mapperly')
assert(A.db.recordNPCs and not next(A.db.npcSightings))
assert(A.NearbyServices.List('repair')[1].worldX==390)
A.LoadServices(1);assert(A.ServicePins[1][1].x==.61)
fire('MERCHANT_SHOW')
local function list() return A.db.npcSightings[42] end
local p=list()[1]
assert(not p.exact and p.worldX==400 and math.abs(p.worldY-900)<.001 and p.side=='A')
assert(A.NearbyServices.List('repair')[1].worldX==400)
A.LoadServices(1);assert(A.ServicePins[1][1].x==.6)
assert(not N.Find(42,500,950,0,'A') and not N.Find(42,390,950,1,'A'))
assert(not N.Find(42,390,950,0,'H') and not N.Find(42,0,950,0,'A'))
assert(A.BundledServices[1].y==390)
UnitPosition=function(unit) if unit=='npc' then return 904,403,1,0 else return 900,400,1,0 end end
fire('QUEST_GREETING');fire('QUEST_DETAIL');fire('QUEST_PROGRESS');fire('QUEST_COMPLETE')
assert(#list()==1 and list()[1].exact and list()[1].worldX==403 and list()[1].worldY==904)
A.QuestNavigation.Find=function()return {id=21,title='Turn in',complete=true} end
local turn=A.QuestNavigation.Locations(21)[1]
assert(turn and turn.source=='observed' and turn.x==.597)
UnitPosition=nil;fire('TRAINER_SHOW')
assert(#list()==1 and list()[1].exact)
A.InitStore(A.db);assert(list()[1].worldX==403)
A.Print=function(s)message=s end
SlashCmdList.MAPPERLY('npcs 42');assert(message:find('Test',1,true))
SlashCmdList.MAPPERLY('npcs off');A.InitStore(A.db)
assert(A.db.recordNPCs==false and not N.Find(42,390,950,0,'A'))
assert(A.NearbyServices.List('repair')[1].worldX==390)
A.LoadServices(1);assert(A.ServicePins[1][1].x==.61)
player.x=.9;fire('GOSSIP_SHOW');assert(#list()==1)
SlashCmdList.MAPPERLY('npcs on')
combat=true;fire('MERCHANT_SHOW');combat=false;assert(#list()==1)
local saved=who
for _,invalid in ipairs({'Player-1-42','GameObject-0-1-2-3-42-0','unknown'}) do
 who=invalid;fire('GOSSIP_SHOW')
end
who=saved
issecretvalue=function(v)return v==saved end;fire('MERCHANT_SHOW');issecretvalue=nil
assert(#list()==1)
fire('PLAYER_INTERACTION_MANAGER_FRAME_SHOW');assert(#list()==2)
assert(N.Find(42,390,950,0,'A').worldX==403)
for i=1,12 do player.x=.05*i;fire('MERCHANT_SHOW') end
assert(#list()==8)
A.InitStore({});assert(A.db.recordNPCs and not next(A.db.npcSightings))
who=nil;fire('QUEST_DETAIL');assert(not next(A.db.npcSightings))
""")
print('PASS: NPC event routing, guarded coordinates, caps, reload, settings and service caches')
