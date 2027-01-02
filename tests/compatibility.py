"""Warn about map conflicts without editing other addons' settings."""
from pathlib import Path
import runpy
r=Path(__file__).resolve().parents[1]
l=runpy.run_path(str(r/'tests/run.py'))['lua']
l.execute('''
local C=A.Compatibility
assert(C and C.Check,'map mover conflict detection required')
InCombatLockdown=function()return false end
A.settingsWindow:Hide();A.navigationWindow:Hide()
if A.JourneySession.frame then A.JourneySession.frame:Hide()end
local db={enabled=true,frames={WorldMapFrame={enabled=true,x=123}}}
local entry={id='WorldMapFrame',defaultEnabled=true}
local api={GetEntryForFrameName=function(id)assert(id=='WorldMapFrame');return entry end,
 IsFrameEnabled=function()error('must not call mutating EQoL query')end}
EnhanceQoLMoverDB=db;EnhanceQoL=nil
assert(not C.Detect(),'stale saved variables alone must not warn')
EnhanceQoL={Mover={db=db,functions=api}}
assert(C.Detect(),'enabled mover and World Map should be detected')
db.enabled=false;assert(not C.Detect());db.enabled=true
db.frames.WorldMapFrame.enabled=false;assert(not C.Detect())
db.frames.WorldMapFrame.enabled=nil;assert(C.Detect(),'entry default should apply without initializing its DB')
assert(db.frames.WorldMapFrame.enabled==nil,'detection must not write defaults')
entry.defaultEnabled=false;assert(not C.Detect());entry.defaultEnabled=true
assert(not C.Check(),'wait for world entry')
C.events:GetScript('OnEvent')(C.events,'PLAYER_ENTERING_WORLD')
A.map:Hide();assert(not C.Check(),'wait for map opening')
A.map:Show()
InCombatLockdown=function()return true end;assert(not C.Check(),'defer in combat')
InCombatLockdown=function()return false end
A.settingsWindow:Show();assert(not C.Check(),'defer other Mapperly dialogs');A.settingsWindow:Hide()
local mode='tint'
Polestar={Get=function(key)assert(key=='maps.reveal');return mode end,LiteMode=function()return false end}
assert(C.Check()and C.frame:IsShown())
assert(C.frame.body:GetText():find('World Map',1,true)and C.frame.body:GetText():find('/reload',1,true))
local moverWarning=C.frame
assert(not C.Check() and C.frame==moverWarning and moverWarning:IsShown(),'do not stack warnings')
C.frame.done:GetScript('OnClick')(C.frame.done)
assert(C.Check() and C.frame:IsShown() and not moverWarning:IsShown(),'show Polestar after the mover warning')
local body=C.frame.body:GetText()
for _,s in ipairs({'Polestar','HD','/polestar options','Unexplored areas','Hidden'}) do
 assert(body:find(s,1,true),'missing Polestar guidance: '..s)
end
assert(mode=='tint','leave Polestar settings alone')
C.frame.done:GetScript('OnClick')(C.frame.done)
assert(not C.Check()and not C.frame:IsShown(),'do not repeat dismissed warning in the same session')
db.frames.WorldMapFrame.enabled=false;C.Check()
assert(not C.frame:IsShown(),'fixed configuration must not warn')
assert(db.enabled==true and db.frames.WorldMapFrame.x==123 and EnhanceQoLMoverDB==db,'preserve external settings')
api.GetEntryForFrameName=function()error('API unavailable')end
assert(not C.Detect(),'unknown entry without explicit enabled setting must not warn')
db.frames.WorldMapFrame.enabled=nil
assert(pcall(C.Detect),'changed or unavailable external API must be safe')
''')
# A new UI session with only Polestar installed.
l.execute("assert(loadstring(...))('Mapperly', A)", (r/'Compatibility.lua').read_text())
l.execute('''
local C=A.Compatibility
local function tick() C.events:GetScript('OnUpdate')(C.events,1) end
EnhanceQoL=nil
PolestarDB={settings={maps={reveal='on'}}}
Polestar=nil
C.events:GetScript('OnEvent')(C.events,'PLAYER_ENTERING_WORLD')
tick();assert(not C.frame,'ignore stale saved settings')
Polestar={Get=function()error('unavailable')end}
tick();assert(not C.frame,'ignore unavailable settings')
local mode,lite='off',false
Polestar.Get=function(key)assert(key=='maps.reveal');return mode end
Polestar.LiteMode=function()return lite end
tick();assert(not C.frame,'Hidden disables reveal')
mode='tint';lite=true
tick();assert(not C.frame,'Lite mode suppresses reveal')
mode='on';lite=false
A.map:Hide();tick();assert(not C.frame,'wait for map opening')
A.map:Show()
InCombatLockdown=function()return true end
tick();assert(not C.frame,'wait for combat to end')
InCombatLockdown=function()return false end
A.settingsWindow:Show();tick();assert(not C.frame,'wait for settings to close')
A.settingsWindow:Hide();tick()
assert(C.frame and C.frame:IsShown() and C.frame.body:GetText():find('Polestar',1,true),'warn for untinted reveal')
assert(A.Announcements.IsBusy(),'Polestar warning must defer other notices')
mode='off';tick();assert(not C.frame:IsShown(),'hide when the conflict is resolved')
mode='on';tick();assert(not C.frame:IsShown(),'only warn once per session')
''')
print('PASS: EnhanceQoL and Polestar map warnings, reveal modes, combat and dialog deferral, independent session dismissal')
