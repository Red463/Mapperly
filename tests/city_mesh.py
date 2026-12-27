"""Stormwind service trips exercise planning, steering and recovery together."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from benchmark_route_matrix import ROOT, runtime

lua = runtime()
for name in ['RouteRecovery.lua','Data/ServiceDirectory.lua','Data/Services.lua',
             'QuestNavigation.lua','NearestServices.lua','NearbyServices.lua']:
    lua.execute('assert(loadstring(...))("Mapperly",A)', (ROOT/name).read_text(encoding='utf8'))
lua.execute("""
local J,M=A.Journey,A.CityMesh
local function valid(plan)
 for i,p in ipairs(plan.points) do
    if not M.Segment(plan.points[i-1] or p,p) then return false end
 end
 return true
end
local inn={mapID=1453,x=.604,y=.753}
local mail={mapID=1453,x=.745,y=.554}
local cathedral={mapID=1453,x=.495,y=.446}
local sites={inn,mail,cathedral}
for _,a in ipairs(sites) do
 for _,b in ipairs(sites) do
  if a~=b then
   local plan,why=J.Plan(a,b,{liveStart=true})
   assert(plan,why)
   assert(plan.cityMesh and #plan.points>3,'Stormwind must use the street mesh')
   assert(not plan.finalPin and valid(plan))
   local start,last=plan.points[1],plan.points[#plan.points]
   assert(start.x==a.x and start.y==a.y and last.x==b.x and last.y==b.y)
   assert(not M.Segment(start,last),'service trips must not cut through walls')
   local strong=assert(J.Plan(a,b,{preferRoads=true,roadPreferenceStrength=5,allowSwimming=false}))
   assert(strong.cityMesh and valid(strong))
   print('Stormwind',a.x,b.x,#plan.points,math.floor(plan.distance+.5))
   J.Install(plan)
   for i,p in ipairs(plan.points) do
    local bend,reason=J.Update(p,true)
    if i==#plan.points then assert(reason=='arrived',reason)
    elseif bend then assert(J.index>i and M.Segment(p,bend),'arrow cut a corner or stalled') end
   end
  end
 end
end
local lower={mapID=1453,x=inn.x,y=inn.y,z=98}
local upper={mapID=1453,x=inn.x,y=inn.y,z=105}
local stairs=assert(J.Plan(lower,upper,{}))
assert(stairs.cityMesh and stairs.distance>10 and not M.Segment(lower,upper))
assert(not J.Plan(inn,mail,{maxWalkingCells=1}),'mesh search must respect caller budget')
assert(not M.Endpoints(inn,{mapID=1429,x=.423,y=.666}))
assert(not M.Endpoints(inn,{mapID=1453,x=.10,y=.05}))
local normal=assert(J.Plan(inn,cathedral,{}))
J.Install(normal)
local segment=A.Terrain.Segment
A.Terrain.Segment=function() error('outdoor mask during a mesh walk') end
assert(not J.Skip(inn),'skipping the first corner goes through a wall')
J.Pause()
assert(not J.Resume(mail))
assert(J.Resume(inn))
local R=A.RouteRecovery
assert(R.Update(inn,0).onRoute)
assert(not R.Update(mail,1).replan and R.Update(mail,4).replan)
A.Terrain.Segment=segment
local P=A.PlanningJob
local finished,failed
C_Map={GetBestMapForUnit=function() return 1453 end,
       GetPlayerMapPosition=function() return {GetXY=function() return cathedral.x,cathedral.y end} end}
UnitPosition=function() return 0,0,0,0 end
local function request()
 assert(J.Request(inn,function(p) finished=p end,function(reason) failed=reason end))
 P.Step()
 assert(P.IsRunning() and not finished,'mesh work must yield')
end
request()
P.Cancel()
assert(not finished and not failed)
request()
while P.IsRunning() do P.Step() end
assert(finished and finished.cityMesh and not finished.finalPin,failed)
assert(P.Recent()[1].progress.cells>0)
local found
assert(A.NearestServices.Request('inn',function(result) found=result end,error))
while P.IsRunning() do P.Step() end
assert(found and found.plan.cityMesh and found.pin.name=='Innkeeper Allison')
local pin={map=1453,x=cathedral.x,y=cathedral.y,name='Cathedral'}
local resolve=A.QuestNavigation.Resolve
A.QuestNavigation.Resolve=function() return pin end
C_Map.GetPlayerMapPosition=function() return {GetXY=function() return inn.x,inn.y end} end
assert(A.QuestNavigation.RouteTarget(pin)==pin,'quest pin moved off its real floor')
A.QuestNavigation.Resolve=resolve
local list=A.NearbyServices.List
A.NearbyServices.List=function() return {pin} end
pin.category='trainer';pin.key='test'
A.Navigation={Start=function(map,x,y,name) return map==1453 and x==49.5 and y==44.6 and name=='Cathedral' end}
assert(A.NearbyServices.Navigate(pin),'nearby services moved the pin off its floor')
A.NearbyServices.List=list

-- Repeat with the service catalogue. Feed the follower map coordinates only,
-- including the stairs to Kendor Kabonka and Jasper Fel.
local seen,count,covered,snapped={},0,0,0
local function visit(v)
 if seen[v.name] or not (v.x < -8300 and v.x > -9050 and v.y < 1150 and v.y > 250) then return end
 seen[v.name]=true
 count=count+1
 local goal={mapID=1453,x=(1722.92-v.y)/1737.504,y=(-7995.83-v.x)/1158.34}
 if not M.Endpoints(inn,goal) then return end
 local plan=assert(J.Plan(inn,goal,{}))
 assert(plan.cityMesh and valid(plan),v.name)
 covered=covered+1
 if plan.cityOffset>0 then snapped=snapped+1 end
 assert(plan.cityOffset<=4)
 J.Install(plan)
 for i,p in ipairs(plan.points) do
    local bend,why=J.Update({mapID=p.mapID,x=p.x,y=p.y},true)
    if not bend then assert(why=='arrived' and i>=#plan.points-3,v.name);break end
    assert(J.index>i and M.Segment(p,bend),v.name)
 end
end
for _,v in ipairs(A.ServiceDirectory[0]) do visit(v) end
for _,v in ipairs(A.BundledServices) do if v.instance==0 then visit(v) end end
assert(covered>=107 and snapped>0)
print('Stormwind service names',count,'routed',covered,'nearby floor',snapped)
""")

# Replay a moving player through the actual HUD callbacks from a blocked
# outdoor cell. The follower must reach the inn without spurious recovery.
for name in ['Theme','Destinations','Buttons','RouteRecovery','Navigation','RouteProgress','RouteStyle','MinimapRoute']:
    lua.execute('assert(loadstring(...))("Mapperly",A)',(ROOT/(name+'.lua')).read_text(encoding='utf8'))
lua.execute("""
local N,J,P=A.Navigation,A.Journey,A.PlanningJob
local p={mapID=1453,x=.495,y=.446}
local now=0
GetTime=function() return now end
GetPlayerFacing=function() return 0 end
C_Map={GetMapInfo=function(id)return {mapID=id,name='Stormwind City',mapType=3} end,
       GetBestMapForUnit=function() return p.mapID end,
       GetPlayerMapPosition=function() return {GetXY=function() return p.x,p.y end} end}
local hbd={GetWorldCoordinatesFromZone=function(_,x,y) return 1722.92-x*1737.504,-7995.83-y*1158.34,0 end}
LibStub=function() return hbd end
UnitPosition=function() return 0,0,0,0 end
assert(N.Start(1453,60.4,75.3,'Inn'))
while P.IsRunning() do P.Step() end
local plan=assert(J.active)
assert(plan.cityMesh and N.target)
local ticks=0
for i=2,#plan.points do
 local a,b=plan.points[i-1],plan.points[i]
 local count=math.ceil(A.TravelNetwork.Distance(a,b))
 for k=1,count do
    p={mapID=1453,x=a.x+(b.x-a.x)*k/count,y=a.y+(b.y-a.y)*k/count}
    now=now+.15
    N.Tick()
    ticks=ticks+1
    assert(not P.IsRunning(),'unexpected background replan '..i)
    if not J.active then break end
 end
 if not J.active then break end
end
assert(not J.active and not N.target,'did not arrive')
print('PASS Stormwind HUD',ticks,'movement ticks')
""")
