"""Replay native map open, cursor exit and binding updates in the controller UI."""
from pathlib import Path
import runpy

root = Path(__file__).resolve().parents[1]
lua = runpy.run_path(str(root / "tests/map_toggle.py"))["l"]
lua.execute("""
local f=A.map
local gamepad=true
InputUtil={IsGamepadUIEnabled=function() return gamepad end}
local create=CreateFrame
local scale=1
local routed=0
MapCanvasPinMixin={CheckMouseButtonPassthrough=function()
    assert(not InCombatLockdown())
    routed=routed+1
end}
CreateFrame=function(kind,name,parent,template)
    local p=create(kind,name,parent,template)
    if template=='MapperlyMapPinTemplate' then
        for k,v in pairs(MapperlyMapPinMixin) do p[k]=v end
        p.icon=p:CreateTexture()
        p.SetOwningMap=function(self,map) self.map=map end
        p.GetMap=function(self) return self.map end
        p.SetPosition=function(self,x,y) self.x,self.y=x,y end
        p.ApplyCurrentScale=function(self) self:SetScale(1/scale) end
    end
    if kind=='Frame' and not parent then coreFrame=p end
    return p
end
assert(loadstring(...))('Mapperly',A)
local events=coreFrame:GetScript('OnEvent')
A.PinsForMap=function(id)
    return {{name='Inn',map=id,category='inn',x=.2,y=.3}}
end
A.db.filters.inn=true
-- Minimize -> SynchronizeDisplayState -> UpdateStateChangeIndicators
-- activates/deactivates binding groups. Detect entry from addon layout.
local sync,show,hide=f.SynchronizeDisplayState,ShowUIPanel,HideUIPanel
local addonSync=false
function f:SynchronizeDisplayState()
    if gamepad and A.applying then addonSync=true end
    sync(self)
end
local native=false
ShowUIPanel=function(self)
    assert(native or not gamepad,'addon entered the gamepad show path')
    show(self)
    assert(not addonSync,'addon ran binding updates before BroadcastShowUIPanelEvent')
end
HideUIPanel=function(self,...)
    assert(native or not gamepad,'addon entered the gamepad hide path')
    hide(self,...)
end
local function toggle()
    native=true
    ToggleWorldMap()
    native=false
end
f.nativeMaximized=true
toggle()
assert(f:IsShown() and not f:IsMaximized(),'native display state must settle')
-- MapCanvas scans every registered pin for the gamepad cursor. OnHide
-- calls OnMouseLeave on hovered pins before the world map clears bindings.
assert(#f.nativePins==0,'gamepad cursor can enter an addon callback during map close')
local pin=assert(A.pinPool[1])
assert(pin:GetParent()==f:GetCanvas() and pin.x==.2 and pin.y==.3 and pin:IsShown())
assert(pin:GetScript('OnClick') and pin:GetScript('OnEnter') and pin:GetScript('OnLeave'))
scale=2
f:OnCanvasScaleChanged()
assert(pin.scale==.5,'marker should keep its screen size')
local before=routed
InCombatLockdown=function() return true end
A.RefreshPins()
assert(A.pinPool[1]==pin and routed==before)
InCombatLockdown=function() return false end
A.FlushPinMouseRouting()
assert(routed==before+1)
A.closeButton:GetScript('OnClick')()
assert(f:IsShown(),'gamepad close must stay with the native binding')
toggle()
assert(not f:IsShown())
SlashCmdList.MAPPERLY('')
assert(not f:IsShown())
toggle()
assert(f:IsShown() and A.pinPool[1]==pin)
gamepad=false
events(coreFrame,'INPUT_DEVICE_INTERFACE_TRANSITION')
assert(#f.nativePins==1 and not pin:IsShown(),'mouse UI must get native pins back')
gamepad=true
events(coreFrame,'INPUT_DEVICE_INTERFACE_TRANSITION')
assert(#f.nativePins==0 and pin:IsShown(),'switching to gamepad must release registered pins')
gamepad=false
events(coreFrame,'INPUT_DEVICE_INTERFACE_TRANSITION')
A.closeButton:GetScript('OnClick')()
assert(not f:IsShown())
""", (root / "Core.lua").read_text(encoding="utf-8"))
print("PASS: native controller map transitions, isolated markers, combat routing and mouse restoration")
