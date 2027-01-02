local _,A=...
local C={ready=false};A.Compatibility=C
local function tableValue(v)return type(v)=='table' and v or nil end
function C.Detect()
    -- EQoL's IsFrameEnabled query initializes saved defaults. Read the active
    -- runtime DB and registry instead; never change another addon's settings.
    local addon=tableValue(_G.EnhanceQoL)
    local mover=addon and tableValue(addon.Mover)
    local db=mover and tableValue(mover.db)
    if not db or db.enabled~=true then return false end
    local frames=tableValue(db.frames)
    local saved=frames and tableValue(frames.WorldMapFrame)
    if saved and type(saved.enabled)=='boolean' then return saved.enabled end
    local functions=tableValue(mover.functions)
    local get=functions and functions.GetEntryForFrameName
    if type(get)~='function' then return false end
    local ok,entry=pcall(get,'WorldMapFrame')
    return ok and type(entry)=='table' and entry.defaultEnabled~=false or false
end
local function polestarReveal()
    -- Polestar resolves profile and layout defaults even when no value is saved.
    local addon=tableValue(_G.Polestar)
    if not addon or type(addon.Get)~='function' then return false end
    if addon.LiteMode then
        local ok,lite=pcall(addon.LiteMode)
        if not ok or lite then return false end
    end
    local ok,mode=pcall(addon.Get,'maps.reveal')
    return ok and (mode=='on' or mode=='tint')
end
local warnings={
    {
        detect=C.Detect,name='MapperlyCompatibilityWindow',
        title='Map position conflict',subtitle='EnhanceQoL World Map mover',
        body="EnhanceQoL's World Map mover is enabled. Both addons manage the same window, which can make Mapperly snap back or reset after changing settings.\n\nIn /eqol: Interface > Mover > World, untick World Map, then /reload.",
        hint='Other EnhanceQoL mover features can stay enabled.',
    },
    {
        detect=polestarReveal,name='MapperlyPolestarWarning',
        title='Map reveal conflict',subtitle='Polestar unexplored areas',
        body="Polestar draws standard artwork over unexplored areas. This can cover Mapperly's HD maps and leave only the edges looking sharp.\n\nOpen /polestar options and go to Map > Rares, travel & zones > Zones and coordinates. Set Unexplored areas to Hidden.",
        hint="You can keep Mapperly's map reveal and other Polestar features enabled.",
    },
}
local function createWarning(warning)
    local U=A.Dialogs
    local f=U.Window(warning.name,warning.title,warning.subtitle,540,350)
    f.body=U.Label(f,warning.body,28,110,'GameFontHighlightSmall')
    f.body:SetSize(484,136);f.body:SetWordWrap(true);f.body:SetJustifyH('LEFT')
    local hint=U.Label(f,warning.hint,28,260,'GameFontDisableSmall');hint:SetWidth(484)
    f.done=U.Action(f,'Got it',400,300,112,function()f:Hide()end)
    f.detect=warning.detect
    return f
end
function C.Check()
    if not C.ready or not A.db then return false end
    if C.frame and C.frame:IsShown() then
        if not C.frame.detect() then C.frame:Hide() end
        return false
    end
    if not A.map or not A.map:IsShown() then return false end
    if InCombatLockdown and InCombatLockdown() then return false end
    if A.Announcements and A.Announcements.IsBusy() then return false end
    for _,warning in ipairs(warnings) do
        if not warning.shown and warning.detect() then
            warning.frame=warning.frame or createWarning(warning)
            C.frame=warning.frame
            A.Dialogs.Show(C.frame)
            warning.shown=C.frame:IsShown()
            return warning.shown
        end
    end
    return false
end
local events=CreateFrame('Frame',nil,UIParent);C.events=events
events:SetSize(1,1);events:SetPoint('TOPLEFT',UIParent,'TOPLEFT',0,0);events:EnableMouse(false)
events:RegisterEvent('PLAYER_ENTERING_WORLD');events:RegisterEvent('PLAYER_LEAVING_WORLD')
events:SetScript('OnEvent',function(_,event)
    C.ready=event=='PLAYER_ENTERING_WORLD'
    if not C.ready and C.frame then C.frame:Hide() end
end)
local elapsed=0
events:SetScript('OnUpdate',function(_,dt)
    if not C.ready then return end
    elapsed=elapsed+dt;if elapsed<1 then return end;elapsed=0
    if C.frame and C.frame:IsShown() or A.map and A.map:IsShown() then C.Check() end
end)
