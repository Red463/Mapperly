"""First combat open, quest-pin refresh, saved geometry, and deferred slash opening."""
from pathlib import Path
import runpy

root = Path(__file__).resolve().parents[1]
lua = runpy.run_path(str(root / "tests/map_toggle.py"))["l"]
lua.execute("""
local create=CreateFrame
CreateFrame=function(...) local f=create(...); testCoreFrame=f; return f end
assert(loadstring(...))("Mapperly", A)
CreateFrame=create
""", (root / "Core.lua").read_text(encoding="utf-8"))
lua.execute("""
local f=A.map
local combat=false
InCombatLockdown=function() return combat end
local function regen()
    combat=false
    testCoreFrame:GetScript('OnEvent')(testCoreFrame,'PLAYER_REGEN_ENABLED')
end

-- The fixture models origin, not the engine taint graph. An addon invocation
-- of Show or the native toggle must not stand in for a binding-originated open.
local bindingOpen=false
local function pressM()
    bindingOpen=true
    ToggleWorldMap()
    bindingOpen=false
end
local questPin={writes=0}
function questPin:SetPassThroughButtons(...)
    assert(not combat or bindingOpen and f.HandleUserActionToggleSelf==nativeMapToggle,
        'quest pin SetPassThroughButtons reached from addon combat open')
    self.writes=self.writes+1
end
function questPin:CheckMouseButtonPassthrough(button)
    self:SetPassThroughButtons()
    self:SetPassThroughButtons(button)
end
testQuestProvider={}
function testQuestProvider:AcquirePin() questPin:CheckMouseButtonPassthrough('RightButton') end
function testQuestProvider:AddQuest() self:AcquirePin() end
function testQuestProvider:RefreshAllData() self:AddQuest() end

for _,theme in ipairs({'gatherly','original'}) do
    for _,compact in ipairs({true,false}) do
        for _,pane in ipairs({true,false}) do
            f:Hide()
            A.db.theme=theme; A.db.compact=compact; A.db.questPane=pane
            A.db.position={x=35,y=-32}; A.db.largePosition={x=45,y=-38}
            A.Theme.Apply(); A.ApplyLayout(true)
            local saved=compact and A.db.position or A.db.largePosition
            local width,height=f:GetWidth(),f:GetHeight()
            local function checkLayout()
                assert(f:GetWidth()==width and f:GetHeight()==height, 'saved map dimensions at open')
                assert(f.point[4]==saved.x and f.point[5]==saved.y, 'saved anchor before first paint')
                assert(f.QuestLog:IsShown()==pane and A.db.questPane==pane, 'saved quest pane')
                assert(not f.BorderFrame:IsShown() and A.bar:IsShown(), 'Mapperly chrome on first paint')
            end
            f.needUpdateDisplayState=true
            local before=questPin.writes
            combat=true; pressM()
            assert(f:IsShown() and questPin.writes==before+2, 'first combat M refreshes native quest pin')
            checkLayout()
            pressM(); assert(not f:IsShown(), 'second combat M closes the map')
            pressM(); checkLayout()
            regen(); checkLayout()
            pressM(); assert(not f:IsShown())
        end
    end
end
combat=true; testMapDisabled=true; pressM()
assert(not f:IsShown(), 'native map-disabled rule')
testMapDisabled=false
SlashCmdList.MAPPERLY(''); SlashCmdList.MAPPERLY('')
assert(not f:IsShown(), 'slash opening waits until combat ends')
regen(); assert(f:IsShown(), 'pending slash opens once')
pressM(); combat=true; SlashCmdList.MAPPERLY('')
pressM(); pressM(); regen()
assert(not f:IsShown(), 'a fulfilled slash request must not reopen a deliberately closed map')
combat=true; SlashCmdList.MAPPERLY(''); testMapDisabled=true
regen(); assert(not f:IsShown(), 'deferred slash respects current game rules')

testMapDisabled=false; pressM()
local selected=1416
f.GetMapID=function() return selected end
f.SetMapID=function(_,id)
    if id~=selected then
        testQuestProvider:RefreshAllData()
        selected=id
    end
end
local function clickDestination(id)
    MapperlyMapPinMixin.OnClick({data={category='border',target=id}},'LeftButton')
end
A.TransportLinks.Show=function() return false end
IsControlKeyDown=function() return false end
A.IsWaypointClick=function() return false end
combat=true; clickDestination(1431); clickDestination(1429)
assert(selected==1416); regen(); assert(selected==1429,'apply latest destination after combat')
combat=true; clickDestination(1431); pressM(); pressM(); regen()
assert(selected==1429,'closing the map cancels a deferred change')
combat=true; clickDestination(1431); selected=1416; regen()
assert(selected==1416,'respect a subsequent native map change')

local function clickControl(name) A.controls[name]:GetScript('OnClick')() end
C_Map.GetMapInfo=function() return {parentMapID=13} end
combat=true; clickControl('parent'); assert(selected==1416)
regen(); assert(selected==13)
C_Map.GetBestMapForUnit=function() return 1429 end
f.EnumeratePinsByTemplate=function() return function() end end
A.StartPlayerLocationPing=function(id) assert(not combat and selected==id); return true end
combat=true; clickControl('locate'); assert(selected==13)
regen(); assert(selected==1429)
local noteOpened=false
C_Map.GetPlayerMapPosition=function(id)
    if id==1429 then return {GetXY=function() return .3,.7 end} end
end
A.ShowNote=function(id,x,y)
    assert(not combat and selected==id and x==.3 and y==.7)
    noteOpened=true
end
selected=1416; combat=true; clickControl('notes'); assert(not noteOpened and selected==1416)
regen(); assert(noteOpened and selected==1429)
""")
print("PASS: first combat M refreshes quest pins in the saved layout, closes on M, and defers slash opening")

# A UI reload can also finish with combat lockdown already active.
cold = runpy.run_path(str(root / "tests/map_toggle.py"), init_globals={"combat_at_attach": True})["l"]
cold.execute("""
local f=A.map
local w,h=f:GetWidth(),f:GetHeight()
assert(not f:IsShown() and not f.BorderFrame:IsShown() and w~=900)
f.needUpdateDisplayState=true
ToggleWorldMap()
assert(f:IsShown() and f.QuestLog:IsShown() and not A.db.compact)
assert(f:GetWidth()==w and f:GetHeight()==h and f.point[4]==45 and f.point[5]==-38)
ToggleWorldMap()
assert(not f:IsShown(), 'M closes a map prepared on an in-combat reload')
""")
print("PASS: in-combat attachment preserves the saved large map, quest pane and position")
