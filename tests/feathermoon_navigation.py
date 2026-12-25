"""Exercise the terrain fallback through the real Feralas mask and navigation UI."""
from pathlib import Path
import runpy

lua = runpy.run_path(str(Path(__file__).with_name('run.py')))['lua']
lua.execute("""
local N,J,S,V=A.Navigation,A.Journey,A.PlanningStatus,A.JourneyView
N.Stop()
A.InitStore({navigationMode='terrain'})
A.map:Hide()
local zone=A.CrossingData.maps[1444]
local player={mapID=1444,x=.30,y=.43}
local hbd={}
function hbd:GetWorldCoordinatesFromZone(x,y,map)
    return zone.west-x*zone.width,zone.north-y*zone.height,zone.instance
end
function hbd:GetZoneCoordinatesFromWorldInstance(x,y,instance,map)
    if instance==zone.instance and map==1444 then return (zone.west-x)/zone.width,(zone.north-y)/zone.height end
end
function hbd:GetPlayerWorldPosition() return self:GetWorldCoordinatesFromZone(player.x,player.y,1444) end
LibStub=function() return hbd end
GetPlayerFacing=function() return 0 end
C_Map.GetBestMapForUnit=function() return 1444 end
C_Map.GetPlayerMapPosition=function() return {GetXY=function() return player.x,player.y end} end
C_Map.GetMapInfo=function() return {mapID=1444,name='Feralas'} end
local function finish()
    while A.PlanningJob.IsRunning() do A.PlanningJob.Step() end
end
-- The nearest connected cell to 61,34 is over 300 yards away.
local pin={map=1444,x=.61,y=.34,name='Feralas'}
assert(N.Start(1444,31,44,'Old route'))
while A.PlanningJob.IsRunning() do A.PlanningJob.Step() end
local target,plan=N.target,J.active
assert(target and plan)
assert(N.Start(1444,61,36,'Cancel this search'))
A.PlanningJob.Step()
assert(A.PlanningJob.IsRunning() and N.target==target and J.active==plan)
S.frame.action:GetScript('OnClick')()
assert(not A.PlanningJob.IsRunning() and N.target==target and J.active==plan)
local function offered()
    local f=S.frame
    assert(f:IsShown() and f.direct and f.direct:IsShown(),f.detail:GetText())
    assert(f.copyReport:IsShown() and f.title:GetText():find('straight%-line'))
    assert(N.target==target and J.active==plan and #A.db.destinationHistory==1)
    return f
end
A.NavigateCommand('61.0 34.0')
finish()
local f=offered()
f.action:GetScript('OnClick')()
assert(not f:IsShown() and N.target==target and J.active==plan)
S.Clear()
N.Start(1444,61,34,'Automatic',{automatic=true})
finish()
assert(not f:IsShown(),'automatic recovery must stay quiet')
V.Preview(pin)
finish()
assert(f.direct:GetText()=='Preview line')
offered().direct:GetScript('OnClick')()
assert(V.plan.kind=='direct' and V.candidate==pin and J.active==plan and N.target==target)
assert(A.db.navigationMode=='terrain' and not f:IsShown())
V.window:Hide()
A.ShowNavigationInput(1444)
local entry=A.navigationWindow
entry.xInput:SetText('61.0');entry.yInput:SetText('34.0');entry.nameInput:SetText('Feralas')
entry.start:GetScript('OnClick')()
finish()
assert(not entry:IsShown() and f.direct:GetText()=='Use straight line')
offered().direct:GetScript('OnClick')()
assert(not f:IsShown() and not J.active and not N.pending and N.frame.icon:IsShown())
assert(N.target.map==1444 and N.target.x==.61 and N.target.y==.34)
assert(A.db.navigationMode=='terrain' and #A.db.destinationHistory==2)
N.ToPin(pin)
finish()
assert(f.direct:IsShown())
assert(N.Start(1444,31,44,'Walk again'))
assert(not f.direct:IsShown() and f.state=='running')
while A.PlanningJob.IsRunning() do A.PlanningJob.Step() end
assert(J.active and N.target.name=='Walk again')
player.x,player.y=.61,.36
N.Start(1444,31,44,'Blocked start')
assert(f.direct:IsShown() and f.detail:GetText():find('starting position'))
N.Stop()
assert(not f:IsShown() and not f.onDirect)
player.x,player.y=.30,.43
hbd.GetPlayerWorldPosition=function() return 0,0,0 end
N.ToPin(pin)
finish()
assert(f:IsShown() and not f.direct:IsShown(),'no direct guidance across instances')
S.Clear()
function hbd:GetPlayerWorldPosition() return self:GetWorldCoordinatesFromZone(player.x,player.y,1444) end
local goal={map=1444,x=.61,y=.36,name='Feralas'}
assert(V.Preview(goal),'61,36 should plan a walk with a final bearing')
finish()
local route=assert(V.plan)
assert(route.kind=='walking' and route.approachDistance>234 and route.approachDistance<235)
assert(route.legs[#route.legs].kind=='direct' and V.steps:GetText():find('234 yd'))
assert(A.Terrain.Validate(route) and not N.target,'the raw pin must stay outside walking geometry')
local last=route.points[#route.points]
assert(math.abs(last.x-.597422)<.00001 and math.abs(last.y-.406924)<.00001)
InCombatLockdown=function() return false end
A.map.GetMapID=function() return 1444 end
A.map:Show();V.Refresh()
assert(V.lines[#route.points]:IsShown() and V.fragments[1]:IsShown(),'preview needs a dashed final segment')
V.start:GetScript('OnClick')()
finish()
assert(J.active and N.target.x==goal.x and N.target.y==goal.y)
assert(f.phase:GetText():find('234 yd') and not f.direct:IsShown())
local history=#A.db.destinationHistory
local walk=J.active
assert(J.Remaining(player)>=walk.approachDistance)
C_Minimap={GetViewRadius=function() return 150 end}
for i=2,#walk.points do
    player.x,player.y=walk.points[i].x,walk.points[i].y
    N.Tick()
end
assert(N.target and not J.active and not N.pending and N.frame.icon:IsShown())
assert(N.frame.remaining:GetText():find('Final approach') and N.frame.label:GetText():find('234 yd'))
assert(#A.db.destinationHistory==history and A.db.navigationMode=='terrain')
assert(V.lines[1]:IsShown() and V.fragments[1]:IsShown())
A.MinimapRoute.Update()
assert(A.MinimapRoute.fragments[1]:IsShown(),'minimap must show the dashed bearing too')
player.x,player.y=(last.x+goal.x)/2,(last.y+goal.y)/2
N.Tick();A.MinimapRoute.Update()
assert(N.frame.label:GetText():find('117 yd') and not A.PlanningJob.IsRunning())
player.x,player.y=goal.x,goal.y
N.Tick()
assert(not N.target and not N.frame:IsShown() and not V.fragments[1]:IsShown())
-- A player who takes their own shortcut should never be sent back to the approach.
player.x,player.y=.30,.43
assert(N.ToPin(goal));finish()
assert(J.active and J.active.finalPin)
player.x,player.y=goal.x,goal.y
N.Tick()
assert(not N.target and not J.active)
""")
print('PASS: Feathermoon hybrid preview, dashed handoff, exact arrival and fallback beyond 300 yd')
