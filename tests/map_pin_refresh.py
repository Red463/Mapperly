"""Replay the FitViewport -> RefreshPins -> MapDiscovery timeout path."""
from pathlib import Path
import runpy

lua = runpy.run_path(str(Path(__file__).with_name("map_toggle.py")))["l"]
lua.execute("""
local f=A.map
local canvas=f:GetCanvas()
local fits,reads,acquired,resets=0,0,0,0
local timers={}
C_Timer={After=function(_,cb) timers[#timers+1]=cb end}
local scroll=f.ScrollContainer
local function fitScale()
    return math.min(scroll:GetWidth()/canvas:GetWidth(),scroll:GetHeight()/canvas:GetHeight())
end
function scroll:HasZoomLevels() return true end
function scroll:IsAtMinZoom() return true end
function scroll:GetCurrentScrollX() return .5 end
function scroll:GetCurrentScrollY() return .5 end
local resize=f.OnFrameSizeChanged
function f:OnFrameSizeChanged()
    fits=fits+1
    resize(self)
    scroll.baseScale=fitScale()
end
function f:ResetZoom() resets=resets+1 end
local acquire=f.AcquirePin
function f:AcquirePin(...)
    acquired=acquired+1
    return acquire(self,...)
end
A.PinsForMap=function(map)
    return {{category='flight',flightNodeID=2,map=map,x=.2,y=.3,name='Flight master'}}
end
A.db.filters.flight=true
local locked=true
C_TaxiMap={GetTaxiNodesForMap=function()
    reads=reads+1
    return {{nodeID=2,isUndiscovered=locked}}
end}
-- Forever's native OnShow calls SetMapID before the addon's OnShow hook.
local show=f:GetScript('OnShow')
f:SetScript('OnShow',function(self)
    self:SetMapID(self:GetMapID())
    show(self)
end)
ToggleWorldMap()
local pin=assert(A.pinPool[1])
assert(pin.flightStatus=='locked')
local function check(label)
    assert(reads==1 and acquired==1 and A.pinPool[1]==pin,
        label..': '..reads..' taxi scans, '..acquired..' pin acquisitions for one flight pin')
end
check('native open')
fits,resets=0,0
scroll.baseScale=fitScale()
for _,cb in ipairs(timers) do cb() end
assert(fits==0 and resets==0,'already fitted map repeated native scale passes')
check('settled viewport')
scroll.baseScale=.01
A.FitViewport()
assert(fits==1 and resets==0,'stale viewport needs a resize, which already centers this map')
function scroll:GetCurrentScrollY() return .3 end
A.FitViewport()
assert(resets==1,'stale pan must still be reset')
check('corrected viewport')
canvas:GetScript('OnSizeChanged')(canvas,1000,600)
check('canvas resize')
local update=A.bar:GetScript('OnUpdate')
for i=1,5 do
    canvas.GetEffectiveScale=function() return 1+i/10 end
    update(A.bar,.16)
end
check('zoom')
locked=false
A.RefreshFlightPinStates()
assert(not pin.flightStatus and reads>1,'new flight information must update badges')
A.db.filters.flight=false
A.Refresh()
assert(#A.pinPool==0,'filter changes still remove pins')
A.db.filters.flight=true
f:SetMapID(1416)
assert(#A.pinPool==1,'map selection after opening must still refresh pins')
ToggleWorldMap()
InCombatLockdown=function() return true end
acquired=0
ToggleWorldMap()
assert(acquired==1,'combat reopen must not acquire pins inside native SetMapID as well as OnShow')
""")
print("PASS: viewport fit, resize and zoom preserve flight pins without repeating taxi scans")
