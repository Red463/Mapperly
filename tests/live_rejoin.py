"""Local detours follow the installed walk, with bounded checks and no search."""
import runpy
from pathlib import Path

root = Path(__file__).resolve().parents[1]
lua = runpy.run_path(str(root / 'tests/journey_navigation.py'))['lua']
for name in ['RouteRecovery','RouteProgress','RouteStyle','JourneyView','MinimapRoute']:
    lua.execute('assert(loadstring(...))("Mapperly",A)', (root / (name+'.lua')).read_text(encoding='utf8'))
lua.execute("""
local R,J,N,V=A.RouteRecovery,A.Journey,A.Navigation,A.JourneyView
local function pt(x,y) return {mapID=1431,x=x/1000,y=y/1000} end
A.TerrainData={version=1,zones={[1431]={status='complete',w=2,h=2,widthYards=1000,heightYards=1000,rows={'w','w'}}}}
local points={pt(400,500),pt(510,500),pt(510,550),pt(700,550)}
local plan={kind='walking',mapID=1431,points=points}
J.Install(plan)
N.target={map=1431,x=.7,y=.55,name='End',worldX=300,worldY=450,instance=0}
local p,now=pt(500,500),0
GetTime=function() return now end
C_Map.GetBestMapForUnit=function() return 1431 end
C_Map.GetPlayerMapPosition=function() return {GetXY=function() return p.x,p.y end} end
C_Minimap={GetViewRadius=function() return 100 end}
J.Request=function() error('unexpected full plan') end
local function tick()
    playerX,playerY,playerInstance=hbd:GetWorldCoordinatesFromZone(p.x,p.y,p.mapID)
    now=now+.1
    N.Tick()
end
A.map:Show();A.map.GetMapID=function() return 1431 end
A.map:GetCanvas():SetSize(1000,1000)
A.db.showJourneyRoute=true;A.db.showMinimapRoute=true
tick()
assert(J.index==2 and not R.Connector(plan))
local pins=refreshes
p=pt(500,515);tick()
assert(J.active==plan and J.index==3 and J.Current()==points[3])
assert(math.abs(N.frame.bearing-N.Bearing(-10,-35))<.0001 and refreshes==pins)
assert(math.abs(J.Remaining(p)-math.sqrt(1325)-190)<.01)
assert(R.Connector(plan) and not R.Connector({points=points}))
local seen
local render=A.RouteStyle.Render
A.RouteStyle.Render=function(segments,...) seen=segments;return render(segments,...) end
V.Refresh()
local ahead=seen[2]
assert(ahead.kind=='ahead' and ahead[1]==500 and ahead[2]==-515 and ahead[3]==510 and ahead[4]==-550)
A.MinimapRoute.Update()
local found
for _,s in ipairs(seen) do
    if s.kind=='ahead' and s.fromPlayer then
        assert(math.abs(s[1]*s[4]-s[2]*s[3])<.001 and math.abs(s[1]^2+s[2]^2-64)<.01)
        found=true
    end
end
assert(found,'minimap should start at the player arrow gap')
local last=V.livePoint
p=pt(495,520);tick()
V.progressDriver:GetScript('OnUpdate')(V.progressDriver,.21)
assert(V.livePoint~=last and V.livePoint.x==p.x and points[2].x==.51 and points[2].y==.5)
for i=1,50 do tick() end
assert(J.active==plan and not N.pending and refreshes==pins)
J.Pause();assert(not R.Connector(plan));J.paused=false
p=pt(510,525);tick();assert(not R.Connector(plan))
V.progressDriver:GetScript('OnUpdate')(V.progressDriver,.21)
assert(not V.livePoint and V.progressFraction==.5)

local probes=0
A.Terrain.Segment=function(a,b) probes=probes+1;return a==b or b==points[2] end
for i=3,2049 do points[i]=pt(510+(i-2)*.2,500) end
R.Clear();J.Install(plan)
p=pt(500,540)
assert(R.Update(p,0).onRoute and probes==5 and J.index==2)
for i=1,100 do assert(R.Update(p,i*.1).onRoute) end
assert(probes==5,'stationary local recovery repeated work')
assert(R.Update(pt(500.5,540),11).onRoute and probes==6,'sub-yard movement only checks the current line')
points[3].breakBefore=true
A.Terrain.Segment=function(a,b) assert(b==points[2]);return true end
assert(R.Update(pt(502,540),12).onRoute and J.index==2)
points[3]=pt(480,501)
assert(R.Update(pt(504,540),13).onRoute and J.index==2,'no jump across a hairpin')
plan.multiZone=true;plan.legs={{kind='walk',first=1,last=2,mapID=1431}}
points[3]=pt(520,510)
J.Install(plan);R.Clear()
assert(R.Update(p,0).onRoute and J.index==2,'do not look past the leg boundary')
""")
print('PASS: immediate HUD, map and minimap steering, stationary reuse and bounded detours')

# Check real visibility on both the Stormwind streets and streamed outdoor tiles.
from world_mesh import world_runtime

lua = world_runtime()
lua.execute('assert(loadstring(...))("Mapperly",A)', (root / 'RouteRecovery.lua').read_text())
lua.execute("""
local J,M,R=A.Journey,A.CityMesh,A.RouteRecovery
for _,row in ipairs({{1453,.495,.446,.604,.753},{1429,.423,.666,.837,.694}}) do
    local map,x,y,u,v=unpack(row)
    local plan=assert(J.Plan({mapID=map,x=x,y=y},{mapID=map,x=u,y=v},{walkingOnly=true}))
    local zone=A.Terrain.Zone(map)
    local advances,blocked=0,0
    for i=2,#plan.points-1 do
        local a,b=plan.points[i-1],plan.points[i]
        local dx,dy=(b.x-a.x)*zone.widthYards,(b.y-a.y)*zone.heightYards
        local length=math.sqrt(dx*dx+dy*dy)
        if length>10 then
            for _,k in ipairs({-15,-7,7,15}) do
                local p={mapID=map,x=(a.x+b.x)/2-k*dy/length/zone.widthYards,
                                   y=(a.y+b.y)/2+k*dx/length/zone.heightYards}
                J.Install(plan);R.Clear();J.index=i
                local result=R.Update(p,0)
                if R.Connector(plan) then
                    assert(result.onRoute and J.OnMesh() and J.index>=i and J.index<=i+4)
                    assert(M.Segment(p,J.Current(),M.FloorHint(plan,J.index,p)),'invalid 3D shortcut')
                    if J.index>i then advances=advances+1 end
                else
                    assert(J.index==i)
                    blocked=blocked+1
                end
            end
        end
    end
    assert(advances>0 and blocked>0)
    print('PASS',map,advances,'forward shortcuts',blocked,'rejected detours')
end
local low={mapID=1453,x=.604,y=.753,z=98}
local high={mapID=1453,x=.604,y=.753,z=105}
local stairs=assert(J.Plan(low,high,{}))
J.Install(stairs);J.index=#stairs.points-1
R.Update(low,0)
assert(not R.Connector(stairs) and J.index==#stairs.points-1,'do not jump to an overlapping floor')
""")
