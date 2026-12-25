"""Replay automatic detours through the HUD with real Ashenvale terrain."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'tools'))
import benchmark_route_matrix as bench

lua = bench.runtime(profile='firm')
for name in ['Theme', 'Destinations', 'Buttons', 'RouteRecovery', 'Navigation',
             'RouteProgress', 'RouteStyle', 'MinimapRoute']:
    lua.execute('assert(loadstring(...))("Mapperly",A)', (root / (name+'.lua')).read_text(encoding='utf8'))
lua.execute("""
local N,J,P=A.Navigation,A.Journey,A.PlanningJob
local p={mapID=1440,x=.729,y=.683}
local m=A.CrossingData.maps[p.mapID]
local now=0
GetTime=function() return now end
GetPlayerFacing=function() return 0 end
C_Map={GetMapInfo=function(id)return {mapID=id,name='Ashenvale',mapType=3} end,
       GetBestMapForUnit=function() return p.mapID end,
       GetPlayerMapPosition=function() return {GetXY=function() return p.x,p.y end} end}
local hbd={GetWorldCoordinatesFromZone=function(_,x,y) return m.west-x*m.width,m.north-y*m.height,m.instance end}
LibStub=function() return hbd end
assert(N.Start(1440,28.6813448654843,20.3167073055504,'West'))
while P.IsRunning() do P.Step() end
local original=assert(J.active)
-- Distance to the current bend and minimap position still move on every tick.
local zone,world=A.Terrain.Zone,hbd.GetWorldCoordinatesFromZone
local zones,conversions=0,0
A.Terrain.Zone=function(...) zones=zones+1;return zone(...) end
hbd.GetWorldCoordinatesFromZone=function(...) conversions=conversions+1;return world(...) end
hbd.GetPlayerWorldPosition=function() return world(hbd,p.x,p.y) end
A.JourneyView={DisplayPlan=function() return J.active end,Refresh=function() end}
C_Minimap={GetViewRadius=function() return 100 end}
A.MinimapRoute.Update()
assert(conversions>=#original.points,'exercise minimap geometry before checking reuse')
local initial=J.Remaining(p)
zones,conversions=0,0
p.x=p.x+.0001
assert(J.Remaining(p)~=initial,'the player-to-bend distance must stay live')
J.index=3
local nextDistance=J.Remaining(original.points[2])
assert(nextDistance<initial and zones<=2,'reuse the unchanged route past the current bend')
A.MinimapRoute.Update()
assert(conversions<=2,'do not project the entire walk into world coordinates every tick')
p.x=.729;J.index=2
A.Terrain.Zone=zone
hbd.GetWorldCoordinatesFromZone=world
local pinRefreshes=0
A.map=CreateFrame('Frame');A.map:Hide()
A.RefreshPins=function() pinRefreshes=pinRefreshes+1 end
local checks=0
local get=A.Structures.Get
A.Structures.Get=function(edge) checks=checks+1;return get(edge) end
-- A frozen timer must still bound work. The profiling timer in the second
-- run advances by one millisecond per terrain progress report.
for _,timed in ipairs({false,true}) do
    local ms,last,peak,frames=0,0,0,0
    debugprofilestop=function() return ms end
    local report=P.PathProgress
    P.PathProgress=function(count)
        if timed then ms=ms+1 end
        last=count
        report(count)
    end
    now=now+1;p.x=.741
    N.Tick();now=now+3.1;N.Tick()
    assert(N.autoReplan and J.active==original)
    while P.IsRunning() do
        local start=last
        P.Step()
        peak=math.max(peak,last-start)
        frames=frames+1
        assert(frames<1000,'automatic route must still finish')
        if not timed and frames==5 then
            p.x=.729;now=now+1;N.Tick()
            assert(not P.IsRunning() and J.active==original,'returning to route cancels recovery')
            now=now+11
            break
        end
    end
    print('Detour',timed and 'timed' or 'frozen',frames,'frames, peak cells',peak,'structure checks',checks)
    assert(peak>0 and peak<=(timed and 16 or 64),'excess terrain work in one automatic frame')
    P.PathProgress=report
end
assert(checks<30,'do not validate every distant bridge on a local detour')
assert(pinRefreshes==0,'recovery should not rebuild pins on a closed world map')
assert(not N.pending and J.active~=original and A.Terrain.Validate(J.active))
assert(math.abs(J.active.distance-4395.7383684364)<.001,'same walking geometry after recovery')
assert(math.abs(J.Remaining(p)-J.active.distance)<.001,'replace cached distances on reroute')
local manual=0
P.Start(function() for i=1,12 do manual=i;P.Checkpoint() end;return {} end)
P.Step()
assert(manual==8,'a later foreground job must retain its normal work allowance')
P.Cancel()
A.map:Show()
N.Stop()
assert(pinRefreshes>0,'visible map must still update its destination pin')
""")
