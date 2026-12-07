"""Native M toggles the prepared Mapperly window with the character's saved preferences."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
runner = root / "tests/run.py"
setup, marker, _ = runner.read_text(encoding="utf-8").partition("lua.execute('''\nA.AttachMap()")
assert marker, "expected the base UI fixture to end at initial map attachment"
context = {"__file__": str(runner)}
exec(compile(setup, str(runner), "exec"), context)
l = context["lua"]
l.globals().testCombatAtAttach = globals().get("combat_at_attach", False)

# Model the Forever QuestLogOwnerMixin display-state decisions. The native
# binding and native panel manager may operate in combat in the client.
l.execute("""
local f = WorldMapFrame
f:Hide()
f.QuestLog:Hide()
InCombatLockdown = function() return testCombatAtAttach end
A.db.questPane=true
A.db.compact=false
A.db.largePosition={x=45,y=-38}
mapCVars = {miniWorldMap=false, questLogOpen=true}
GetCVarBool = function(name) return mapCVars[name] end
SetCVar = function(name, value)
    assert(mapCVars[name] ~= nil, 'unexpected CVar')
    mapCVars[name] = tostring(value) == '1'
end
local function panelAnchor(self) self:SetPoint('TOPLEFT', UIParent, 'TOPLEFT', 16, -94) end
ShowUIPanel = function(self)
    if not self:IsShown() then panelAnchor(self); self:Show() end
end
HideUIPanel = function(self) self:Hide() end
f.SynchronizeDisplayState = function(self)
    if self:IsShown() then panelAnchor(self) end
end
f.IsMaximized = function(self) return self.nativeMaximized == true end
local minimize, maximize, setPane = f.Minimize, f.Maximize, f.SetQuestLogPanelShown
local hiddenPaneChanges=0
f.Minimize = function(self)
    self.nativeMaximized=false
    minimize(self)
    self:SynchronizeDisplayState()
end
f.Maximize = function(self) self.nativeMaximized=true; maximize(self) end
f.SetQuestLogPanelShown = function(self, shown)
    if shown ~= self.QuestLog:IsShown() then
        -- Forever writes UIPanelLayout-extraWidth and calls UpdateUIPanelPositions
        -- on this branch, even when the map itself is closed.
        if not self:IsShown() then hiddenPaneChanges=hiddenPaneChanges+1 end
        self:SetWidth(shown and 1035 or 702)
        setPane(self, shown)
    end
end
local function applyOpenState(self)
    local changedMode=false
    if GetCVarBool('miniWorldMap') then
        if self.nativeMaximized ~= false then self:Minimize(); changedMode=true end
        self:SetQuestLogPanelShown(GetCVarBool('questLogOpen'))
    elseif not self:IsMaximized() then
        self:SetQuestLogPanelShown(false)
        self:Maximize()
    end
    if not changedMode then self:SynchronizeDisplayState() end
end
f:SetScript('OnShow', function(self)
    if self.needUpdateDisplayState then
        applyOpenState(self)
        self.needUpdateDisplayState=nil
    end
    if testQuestProvider then testQuestProvider:RefreshAllData() end
end)
function f:HandleUserActionToggleSelf()
    if self:IsShown() and (self:IsMaximized() or
        GetCVarBool('miniWorldMap') and GetCVarBool('questLogOpen') == self.QuestLog:IsShown()) then
        HideUIPanel(self)
    else
        ShowUIPanel(self)
        if self:IsShown() then applyOpenState(self) end
    end
end
nativeMapToggle = f.HandleUserActionToggleSelf
ToggleWorldMap = function()
    if not testMapDisabled then return f:HandleUserActionToggleSelf() end
end
local binding = ToggleWorldMap
A.AttachMap()
assert(f.HandleUserActionToggleSelf == nativeMapToggle and ToggleWorldMap == binding,
    'combat quest refresh must be reached through the original native map binding and method')
assert(not f:IsShown(), 'preparing the layout must keep a closed map closed')
assert(hiddenPaneChanges==0, 'closed-map attachment changed shared quest panel layout')
A.SelectQuestPane(false); A.SelectQuestPane(true)
assert(hiddenPaneChanges==0, 'changing a preference before first open changed shared quest panel layout')
local ui=A.QuestNavigationUI
for _,levelUp in ipairs({false,true}) do
    ui.dirty=nil
    local event=ui.driver:GetScript('OnEvent')
    event(ui.driver,'QUEST_TURNED_IN',71)
    event(ui.driver,'QUEST_LOG_UPDATE')
    if levelUp then event(ui.driver,'PLAYER_LEVEL_UP',20) end
    ui.driver:GetScript('OnUpdate')(ui.driver,.25)
    assert(ui.dirty and not f:IsShown() and hiddenPaneChanges==0,
        'quest turn-in must leave a closed map alone and retain the pending quest list refresh')
end
""")

if __name__ == "__main__":
    l.execute("""
    local f=A.map
    for _,mini in ipairs({false,true}) do
        for _,log in ipairs({false,true}) do
            for _,compact in ipairs({false,true}) do
                for _,pane in ipairs({false,true}) do
                    mapCVars.miniWorldMap=mini; mapCVars.questLogOpen=log
                    A.db.compact=compact; A.SelectQuestPane(pane)
                    ToggleWorldMap()
                    assert(f:IsShown() and not f:IsMaximized() and f.QuestLog:IsShown()==pane)
                    assert(A.db.compact==compact, 'both Mapperly sizes are native windowed maps')
                    ToggleWorldMap()
                    assert(not f:IsShown(), 'second M must close in one press')
                end
            end
        end
    end
    """)
    print("PASS: native M opens and closes across character and Mapperly display preferences")
