"""Read-only diagnostic capture: bounded events, native error stacks and taint owners."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'.test-deps'))
from lupa.lua51 import LuaRuntime
lua=LuaRuntime(unpack_returned_tuples=True)
lua.execute((root/'tests/wow.lua').read_text())
lua.execute('''
fakeUI();A={version='test',map=WorldMapFrame};GetTime=function()return 12 end
ObjectiveTrackerFrame={IsShown=function()return true end}
local create=CreateFrame
CreateFrame=function(kind,...)
 local f=create(kind,...)
 if kind=='FontString' then f.GetStringWidth=function(self)return #self:GetText()*7 end end
 return f
end
InCombatLockdown=function()return true end
GetBuildInfo=function()return '1.60.1','71037','date',16001 end
UnitName=function()return 'PrivatePlayer' end;UnitGUID=function()return 'PrivateGUID' end
GetRealmName=function()return 'PrivateRealm' end
issecretvalue=function(v)return v=='SECRET' end
issecurevariable=function(t,k)
 if k=='expandedMapInsetsByMapID' or t==ObjectiveTrackerFrame and k=='OnAnyEditModeSystemAnchorChanged' then return false,'Mapperly' end
 return true
end
debugstack=function()return 'Blizzard_MapCanvas.lua:331 PrivatePlayer PrivateGUID PrivateRealm' end
hooksecurefunc=function()error('Diagnostic must not hook native execution')end
seterrorhandler=function()error('Diagnostic must not replace the error handler')end
ScriptErrorsFrame={GetCount=function()return 4 end,GetErrorData=function(_,i)
 if i==1 then return {message='Unrelated error',stack='do not include'} end
 if i==2 then return {message="GetAuraDataByIndex(): tainted by Mapperly",stack='EditModeManager.lua:87 PrivatePlayer',count=1} end
 if i==3 then return {message='SECRET',stack='SECRET'} end
 if i==4 then return {message='Newest Mapperly warning',stack='EditModeManager.lua:1054',count=3,time='09:48:58',locals='DO NOT READ LOCALS'} end
end}
SlashCmdList.MAPPERLY=function(msg)oldCommand=msg end
A.Print=function()end
local taint='0'
GetCVar=function(key) assert(key=='taintLog');return taint end
SetCVar=function(key,value) assert(key=='taintLog');taint=tostring(value) end
time=function()return 1796924312 end
callbacks={}
C_Timer={After=function(delay,cb)callbacks[#callbacks+1]=cb end}
''')
lua.execute('assert(loadstring(...))("Mapperly",A)',(root/'tools/diagnostics/TaintDiagnostics.lua').read_text())
for name in ['Buttons.lua','Dialogs.lua','Shell.lua']:
    lua.execute('assert(loadstring(...))("Mapperly",A)',(root/name).read_text())
lua.execute('''
local D=A.TaintDiagnostics
local onEvent=D.events:GetScript('OnEvent')
onEvent(D.events,'ADDON_LOADED','Mapperly')
assert(GetCVar('taintLog')=='1','enable client blocked-action tracing automatically')
WorldMapFrame:Hide()
A.taintTestDeferredLayout=true
onEvent(D.events,'PLAYER_LEVEL_UP',37,'PrivatePlayer')
WorldMapFrame:Show()
A.layoutReady=true
onEvent(D.events,'PLAYER_SPECIALIZATION_CHANGED','player')
onEvent(D.events,'EDIT_MODE_LAYOUTS_UPDATED','PrivateGUID')
onEvent(D.events,'LUA_WARNING','Unrelated warning from Mapperly')
onEvent(D.events,'LUA_WARNING','SECRET')
onEvent(D.events,'LUA_WARNING','GetAuraDataByIndex(): Auras cannot be accessed when secret while tainted by Mapperly PrivateRealm')
local function event(addon,fn)D.events:GetScript('OnEvent')(D.events,'ADDON_ACTION_BLOCKED',addon,fn)end
event('OtherAddon','Other()');event('SECRET','SECRET')
assert(D.total==0,'Only readable Mapperly blocked actions belong in this capture')
event('Mapperly','Button:SetPassThroughButtons()')
local getError=ScriptErrorsFrame.GetErrorData
ScriptErrorsFrame.GetErrorData=function(self,i)
 if i==1 then return {message='GetAuraDataByIndex(): restricted',stack='ShouldShowMawBuffs inner callback'} end
 return getError(self,i)
end
for _,cb in ipairs(callbacks) do cb() end
local db=MapperlyTaintDiagnosticsDB
local ownership=issecurevariable
local scroll={}
A.map.ScrollContainer=scroll
local owner=nil
issecurevariable=function(t,k)
 if t==scroll and k=='targetScrollY' then return owner==nil,owner end
 return ownership(t,k)
end
local combat=InCombatLockdown
InCombatLockdown=function() return false end
A.PositionMap=function() end
A.RefreshCanvas=function() end
A.map.OnFrameSizeChanged=function() owner='Mapperly' end
A.FitViewport()
InCombatLockdown=combat
for i=1,30 do owner=nil; D.ScrollOwner('native reset'); owner='Mapperly'; D.ScrollOwner('later layout') end
local evidence=D.Build()
assert(evidence:find('before viewport resize -> after viewport resize',1,true),'retain first Mapperly scroll transition after later changes')
onEvent(D.events,'PLAYER_LEVEL_UP',38)
assert(db.levels[#db.levels].report:find('before viewport resize -> after viewport resize',1,true))
issecurevariable=ownership
assert(#db.aura==1 and #db.blocked==1,'capture incidents before logout without a slash command')
assert(db.aura[1].time==time() and db.aura[1].report:find('new level=37',1,true))
assert(db.aura[1].report:find('EditModeManager.lua:87',1,true))
assert(not db.aura[1].report:find('inner callback',1,true) and db.aura[1].nativeFollowup:find('inner callback',1,true))
assert(db.levels[1].detail=='37' and db.levels[1].nativeFollowup:find('inner callback',1,true))
assert(db.aura[1].detail:find('[private]',1,true))
local report=D.Build()
assert(report:find('Button:SetPassThroughButtons()',1,true) and report:find('Blizzard_MapCanvas.lua:331',1,true))
assert(report:find('EditModeManager.lua:87',1,true),'Preserve the full native warning stack')
assert(report:find('PLAYER_LEVEL_UP combat=true map shown=false layout applied=false startup layout deferred=true new level=37',1,true))
assert(report:find('PLAYER_SPECIALIZATION_CHANGED combat=true map shown=true layout applied=true',1,true))
assert(report:find('EDIT_MODE_LAYOUTS_UPDATED combat=true map shown=true',1,true))
assert(report:find('LUA_WARNING combat=true map shown=true',1,true))
assert(report:find('Auras cannot be accessed when secret while tainted by Mapperly [private]',1,true))
assert(report:find('09:48:58 (count 3)',1,true))
assert(report:find('Newest Mapperly warning',1,true)<report:find('EditModeManager.lua:87',1,true))
assert(report:find('ObjectiveTrackerFrame.OnAnyEditModeSystemAnchorChanged: tainted by Mapperly',1,true))
assert(report:find('expandedMapInsetsByMapID: tainted by Mapperly',1,true))
assert(not report:find('PrivatePlayer',1,true) and not report:find('PrivateGUID',1,true) and not report:find('PrivateRealm',1,true))
assert(not report:find('SECRET',1,true) and not report:find('Unrelated error',1,true))
assert(not report:find('Unrelated warning',1,true) and not report:find('DO NOT READ LOCALS',1,true))
for i=1,100 do event('Mapperly','Button:SetPassThroughButtons()')end
assert(D.total==101 and #D.entries<=D.limit)
assert(#db.blocked==1 and db.blocked[1].count==101 and db.blocked[1].lastEntry:find('Blizzard_MapCanvas',1,true))
for i=1,100 do onEvent(D.events,'EDIT_MODE_LAYOUTS_UPDATED') end
assert(#D.timeline==D.limit and #D.entries==D.limit,'Layout events and blocked actions have independent limits')
D.events:GetScript('OnEvent')(D.events,'PLAYER_LOGOUT')
assert(type(MapperlyTaintDiagnosticsDB.report)=='string')
assert(GetCVar('taintLog')=='0','restore the previous logging setting at logout')
local aura=db.aura[1]
onEvent(D.events,'ADDON_LOADED','Mapperly')
onEvent(D.events,'PLAYER_LOGOUT')
assert(db.aura[1]==aura and #db.blocked<=8,'quiet sessions and pin bursts must preserve aura incidents')
SetCVar('taintLog','2')
onEvent(D.events,'ADDON_LOADED','Mapperly')
onEvent(D.events,'PLAYER_LOGOUT')
assert(GetCVar('taintLog')=='2','preserve an existing client logging preference')
local before=D.total;SlashCmdList.MAPPERLY('help');assert(oldCommand=='help' and D.total==before)
D.Open();assert(not D.frame,'Do not create the report window in combat')
InCombatLockdown=function()return false end
D.Open();local window=D.frame;assert(window:IsShown() and window.edit:GetText():find('Mapperly taint investigation',1,true))
window:Hide();D.Open(true);assert(D.frame==window and window.edit:GetText()==MapperlyTaintDiagnosticsDB.report)
ScriptErrorsFrame.GetErrorData=function()error('Unavailable')end
issecurevariable=function()error('Unavailable')end
assert(type(D.Build())=='string','Inaccessible diagnostics must not break reporting')
''')
print('PASS: bounded level-up and blocked-action capture, recent native stacks, ownership, privacy and unavailable APIs')
