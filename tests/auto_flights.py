"""Exercise live taxi offers against an installed walking and flight journey."""
from pathlib import Path
import runpy

root=Path(__file__).resolve().parents[1]
lua=runpy.run_path(str(root/'tests/flight_navigation.py'))['lua']
lua.execute('''
local create=CreateFrame
CreateFrame=function(...)
 local frame=create(...)
 function frame:RegisterEvent(event)
  if event=='TAXIMAP_OPENED' then events=self end
 end
 return frame
end
''')
lua.execute('assert(loadstring(...))("Mapperly",A)',(root/'Core.lua').read_text(encoding='utf8'))
lua.execute('''
local N,J,F=A.Navigation,A.Journey,A.Flights
local fire=events:GetScript('OnEvent')
UnitName=function() return 'Flight master' end
A.Refresh=function() end
N.Stop();F.Closed();A.InitStore({})
local taxi,shift,combat=false,false,false
local money,price=100,100
local guid='Player-Flight'
UnitGUID=function() return guid end
UnitOnTaxi=function() return taxi end
IsShiftKeyDown=function() return shift end
InCombatLockdown=function() return combat end
GetMoney=function() return money end
GetTaxiMapID=function() return 146 end
local source={nodeID=2,slotIndex=3,state=0}
local destination={nodeID=4,slotIndex=17,state=1}
local rows={source,destination,{nodeID=8,slotIndex=4,state=1}}
C_TaxiMap={GetAllTaxiNodes=function() return rows end}
TaxiNodeCost=function(slot) if slot==4 then return 10 end;return price end
local taken={}
TakeTaxiNode=function(slot) taken[#taken+1]=slot end
assert(F.Opened());F.Closed()
assert(#taken==0 and F.Character().offers[2][4].fare==100)
assert(N.Start(1429,60,50,'Flight destination'))
while A.PlanningJob.IsRunning() do A.PlanningJob.Step() end
local plan=J.active
assert(J.Leg().kind=='walk' and plan.legs[2].transport.toNodeID==4)
assert(A.db.autoTakeFlights==true)
fire(events,'TAXIMAP_OPENED',0)
assert(#taken==1 and taken[1]==17,'take the live destination slot during the final walk')
assert(not N.pending and J.active==plan and J.Leg().kind=='walk','wait for real takeoff before advancing')
fire(events,'TAXI_NODE_STATUS_CHANGED')
fire(events,'TAXIMAP_OPENED',0)
fire(events,'TAXIMAP_CLOSED')
assert(#taken==1 and not N.pending,'one request per interaction, no competing replan')
taxi=true;N.Tick()
assert(J.Leg().transport and J.transportState.flightSeen)
taxi=false

-- Keep the installed route fixed across independent manual fallbacks.
local replans=0
N.OnFlightsChanged=function() replans=replans+1 end
local function manual()
 local before=#taken
 F.Opened();F.Collect();F.Closed()
 assert(#taken==before,'unexpected flight purchase')
end
manual() -- previously boarded flight
J.transportState={}
A.db.autoTakeFlights=false;manual();A.db.autoTakeFlights=true
A.db.useFlights=false;manual();A.db.useFlights=true
J.paused=true;manual();J.paused=false
N.pending={};manual();N.pending=nil
N.deferredRoutingTarget={};manual();N.deferredRoutingTarget=nil
shift=true;manual();shift=false
combat=true;manual();combat=false
taxi=nil;manual();taxi=true;manual();taxi=false
guid='Player-Other';manual();guid='Player-Flight'
source.nodeID=8;manual();source.nodeID=2
destination.state=2;manual();destination.state=1
destination.isMapLayerTransition=true;manual();destination.isMapLayerTransition=nil
rows[4]={nodeID=7,slotIndex=17,state=1};manual()
rows[4]={nodeID=4,slotIndex=18,state=1};manual();rows[4]=nil
local live=rows
rows={source};manual();rows=live
money=99;manual();money=nil;manual();money=1000
price=nil;manual();price=101;manual()
local hidden={}
issecretvalue=function(v) return v==hidden end
price=hidden;manual();price=0;money=0
destination.slotIndex=22
local update=F.driver:GetScript('OnUpdate')
rows={};assert(not F.Opened() and F.driver:IsShown());update()
assert(not F.driver:IsShown())
rows=live;F.Collect();F.Closed()
assert(#taken==1,'a later discovery update cannot spend money after the retry')
rows={};assert(not F.Opened());F.Closed();rows=live;update()
assert(#taken==1,'closing cancels the retry')
rows={};assert(not F.Opened());rows=live;J.paused=true;update();J.paused=false;F.Closed()
assert(#taken==1,'recheck the active route before retrying')
rows={};shift=true;assert(not F.Opened());rows=live;shift=false;update();F.Closed()
assert(#taken==1,'remember a manual override even if Shift is released before the retry')
rows={};assert(not F.Opened());rows=live;update();F.Collect();F.Closed()
assert(#taken==2 and taken[2]==22,'retry a late map once, including free flights')
local before=replans
TakeTaxiNode=function() error('blocked') end
assert(F.Opened() and replans==before+1,'failed selection preserves normal discovery and routing')
F.Closed()
TakeTaxiNode=nil;assert(F.Opened());F.Closed()
''')
print('PASS: default flight selection, live slots and fares, takeoff, manual fallback and retry')
