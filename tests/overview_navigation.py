"""Replay the 1.2.21 Riverglades report through the shipped projections and planner."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "tools"))
from benchmark_route_matrix import runtime

lua = runtime("Alliance", "moderate")
lua.execute("""
WOW_PROJECT_ID=1; WOW_PROJECT_CAMELOT=1
IsLoggedIn=function() return false end
CreateVector2D=function(x,y) return {GetXY=function() return x,y end} end
UnitPosition=function() return -8235.8,-5795.4,0,0 end
GetPlayerFacing=function() return 0 end
C_Map={GetMapInfo=function() end,GetMapChildrenInfo=function() end}
A.db.useZeppelins=false
A.map=WorldMapFrame;A.map:Hide()
""")
for name in ["Libs/LibStub", "Libs/CallbackHandler-1.0", "Libs/HereBeDragons-2.0",
             "Destinations", "Navigation", "Pins", "JourneyView"]:
    lua.execute('assert(loadstring(...))("Mapperly",A)', (root / (name + ".lua")).read_text(encoding="utf8"))

lua.execute("""
local N,J,V=A.Navigation,A.Journey,A.JourneyView
local hbd=LibStub('HereBeDragons-2.0')
for id,m in pairs(A.CrossingData.maps) do
    hbd.mapData[id]={m.width,m.height,m.west,m.north,instance=m.instance}
end
-- Simulate native map bounds and hit tests. Use HBD's real Forever world transforms.
hbd.mapData[947]={45000,30000,32600,9900,instance=0}
hbd.mapData[1414]={16000,24000,7000,12000,instance=1}
C_Map.GetBestMapForUnit=function() return 2548 end
C_Map.GetPlayerMapPosition=function() return CreateVector2D(.804891,.547151) end
C_Map.GetMapInfo=function(id)
    local m=A.CrossingData.maps[id]
    return {mapID=id,name=m and m.name or 'Overview',mapType=id==947 and 1 or id==1414 and 2 or 3}
end
local pin={map=947,x=.284667,y=.633818,name='Reported destination'}
local function near(x,y) return math.abs(x-y)<.000001 end
local cx,cy=hbd:TranslateZoneCoordinates(pin.x,pin.y,947,1414)
C_Map.GetMapInfoAtPosition=function(id,x,y)
    if id==947 and near(x,pin.x) and near(y,pin.y) then return C_Map.GetMapInfo(1414) end
    if id==1414 and near(x,cx) and near(y,cy) then return C_Map.GetMapInfo(1445) end
end
local function finish()
    while A.PlanningJob.IsRunning() do A.PlanningJob.Step() end
end
assert(N.ToPin(pin))
assert(N.pending.map==1445 and not N.target)
finish()
local target,plan=N.target,J.active
assert(target and plan,N.planningError)
assert(target.map==1445 and target.instance==1 and target.name==pin.name)
assert(near(target.x,.586003) and near(target.y,.601))
assert(plan.legs[1].mapID==2548 and plan.legs[#plan.legs].mapID==1445)
local projected=N.PinForMap(947)
assert(near(projected.x,pin.x) and near(projected.y,pin.y))
assert(A.db.destinationHistory[1].map==1445)
local preview
V.Show=function(_,candidate) preview=candidate end
assert(V.Preview(pin));finish()
assert(preview.map==1445 and pin.map==947 and pin.x==.284667)
assert(not N.Start(947,50,50,'Ocean'))
assert(N.target==target and J.active==plan and not N.pending and #A.db.destinationHistory==1)
assert(N.Start(1414,cx*100,cy*100,pin.name,{mode='direct'}))
assert(N.target.map==1445 and N.target.instance==1 and #A.db.destinationHistory==1)
""")
print("PASS: Riverglades to Dustwallow from Azeroth, preview, direct mode and unresolved ocean")
