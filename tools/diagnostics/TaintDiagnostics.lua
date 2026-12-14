-- Diagnostic build only. Read existing errors and request the client's
-- blocked-action trace for this session. Never inspect aura values or locals.
local _,A=...
local D={entries={},timeline={},total=0,limit=16,maxBytes=58000};A.TaintDiagnostics=D
local function readable(v)return not (issecretvalue and issecretvalue(v))end
local function text(v)
    if not readable(v) then return '<secret>' end
    if type(v)=='string' then return v end
    if type(v)=='number' or type(v)=='boolean' then return tostring(v) end
    return '-'
end
local function call(fn,...)
    if type(fn)~='function' then return end
    local ok,a,b,c,d=pcall(fn,...);if ok then return a,b,c,d end
end
local function state()
    return 'combat='..text(call(InCombatLockdown))..' map shown='..text(A.map and call(A.map.IsShown,A.map))
        ..' layout applied='..text(A.layoutReady==true)..' startup layout deferred='..text(A.taintTestDeferredLayout==true)
end
local function clean(s)
    for _,private in pairs({(call(UnitName,'player')),(call(UnitGUID,'player')),(call(GetRealmName))}) do
        if readable(private) and type(private)=='string' and #private>0 then s=s:gsub(private:gsub('([^%w])','%%%1'),'[private]') end
    end
    return s:gsub('|','/')
end
local function ownership(lines,label,object,keys)
    if not readable(object) or (type(object)~='table' and type(object)~='userdata') then return end
    for _,key in ipairs(keys) do
        local secure,by=call(issecurevariable,object,key)
        local state=readable(secure) and (secure==true and 'secure' or secure==false and 'tainted by '..text(by) or 'unavailable') or 'unavailable'
        lines[#lines+1]=label..'.'..key..': '..state
    end
end
-- Sample the ownership flag only. A change between samples narrows the time
-- interval but does not identify an individual write inside a native callback.
local scrollSample,scrollOwner,firstMapperlyScroll
local scrollChanges={}
function D.ScrollOwner(label)
    local map=A.map or WorldMapFrame
    local scroll=map and map.ScrollContainer
    if type(scroll)~='table' or not issecurevariable then return end
    local secure,by=call(issecurevariable,scroll,'targetScrollY')
    if not readable(secure) or type(secure)~='boolean' then return end
    local owner=secure and 'secure' or 'tainted by '..text(by)
    if owner~=scrollOwner then
        local entry=text(call(GetTime))..' '..(scrollSample or 'first observation')..' -> '..label
            ..' ('..(scrollOwner or 'unobserved')..' -> '..owner..')'
        if not firstMapperlyScroll and owner=='tainted by Mapperly' then
            firstMapperlyScroll=clean(entry..'\n'..text(call(debugstack,2,12,0)):sub(1,1800))
        end
        scrollChanges[#scrollChanges+1]=entry
        if #scrollChanges>12 then table.remove(scrollChanges,1) end
    end
    scrollSample,scrollOwner=label,owner
end
local function nativeErrors(lines)
    local frame=ScriptErrorsFrame
    if type(frame)~='table' or type(frame.GetErrorData)~='function' then lines[#lines+1]='Native error list unavailable.';return end
    local count=call(frame.GetCount,frame)
    local first,last,step=1,1000,1
    if readable(count) and type(count)=='number' then first,last,step=count,math.max(1,count-999),-1 end
    local found=0
    for i=first,last,step do
        local err=call(frame.GetErrorData,frame,i)
        if not readable(err) or type(err)~='table' then break end
        if canaccesstable and not canaccesstable(err) then break end
        local message=readable(err.message) and type(err.message)=='string' and err.message
        local stack=readable(err.stack) and type(err.stack)=='string' and err.stack or ''
        if message and (message:find('Mapperly',1,true) or stack:find('AddOns/Mapperly/',1,true)
                or stack:find('ShouldShowMawBuffs',1,true) and message:find('GetAuraDataByIndex',1,true)) then
            found=found+1
            lines[#lines+1]=text(err.time)..' (count '..text(err.count)..') '..message:sub(1,8000)..'\n'..stack:sub(1,12000)
            if found==4 then break end
        end
    end
    if found==0 then lines[#lines+1]='No readable Mapperly errors in the native list.' end
end
function D.Build()
    local v,b=call(GetBuildInfo)
    local lines={'Mapperly taint investigation: '..text(A.version),'Client: '..text(v)..' build='..text(b),
        'Current state: '..state()..' map ID='..text(A.map and call(A.map.GetMapID,A.map))
            ..' level='..text(call(UnitLevel,'player'))..' drawer='..text(A.drawerKey),
        'Client taintLog setting: '..text(D.taintLog),
        'Mapperly pin routing deferrals this session: '..(D.pinDeferrals or 0)
            ..' last category='..text(D.lastPinCategory),
        'Blocked actions: '..D.total..'; retained: '..#D.entries,
        'First Mapperly targetScrollY observation: '..(firstMapperlyScroll or 'none observed'),
        'Recent targetScrollY ownership changes:\n'..table.concat(scrollChanges,'\n'),
        'Event stacks show where WoW delivered the warning. Compare the client taint.log for earlier calls.',
        '\nNative ownership (current state):'}
    ownership(lines,'Global',_G,{'WorldMapFrame','ShowUIPanel','HideUIPanel','EditModeManagerFrame'})
    ownership(lines,'WorldMapFrame',A.map,{'HandleUserActionToggleSelf','SetMapID','mapID','expandedMapInsetsByMapID','dataProviders'})
    ownership(lines,'ScrollContainer',A.map and A.map.ScrollContainer,{'targetScrollY','targetScrollX','currentScrollY','currentScale','targetScale'})
    ownership(lines,'MapCanvasPinMixin',MapCanvasPinMixin,{'CheckMouseButtonPassthrough'})
    ownership(lines,'EditModeManagerFrame',EditModeManagerFrame,{'registeredSystemFrames','ShowSystemSelections','HideSystemSelections','UpdateLayoutInfo','InvokeOnAnyEditModeSystemAnchorChanged'})
    for _,name in ipairs({'ObjectiveTrackerFrame','ScenarioObjectiveTracker','EditModeObjectiveTrackerSystemMixin'}) do
        ownership(lines,name,_G[name],{'OnAnyEditModeSystemAnchorChanged','Update','LayoutContents'})
    end
    ownership(lines,'C_UnitAuras',C_UnitAuras,{'GetAuraDataByIndex'})
    for _,name in ipairs({'BuffFrame','DebuffFrame','PlayerFrame','TargetFrame'}) do
        ownership(lines,name,_G[name],{'OnEditModeEnter','OnEditModeExit','Update','UpdateAuras'})
    end
    lines[#lines+1]='\nNative Mapperly and related Maw aura errors:'
    nativeErrors(lines)
    lines[#lines+1]='\nRecent level-up and Edit Mode events (session time in seconds):'
    for _,entry in ipairs(D.timeline) do lines[#lines+1]=entry end
    lines[#lines+1]='\nBlocked-action capture:'
    for _,entry in ipairs(D.entries) do lines[#lines+1]=entry end
    return clean(table.concat(lines,'\n')):sub(1,D.maxBytes)
end
function D.Open(previous)
    if InCombatLockdown and InCombatLockdown() then A.Print('Open the taint report after combat. Capture is still running.');return end
    local report=previous and MapperlyTaintDiagnosticsDB and MapperlyTaintDiagnosticsDB.report or not previous and D.Build()
    if type(report)~='string' then A.Print('No saved report is available.');return end
    local U=A.Dialogs;local f=D.frame
    if not f then
        f=U.Window('MapperlyTaintReportWindow','Mapperly taint report','Press Ctrl+C to copy. Nothing is sent automatically.',740,580);D.frame=f
        local scroll=CreateFrame('ScrollFrame',nil,f,'UIPanelScrollFrameTemplate')
        scroll:SetPoint('TOPLEFT',f,'TOPLEFT',24,-100);scroll:SetSize(666,400)
        f.edit=U.Input(scroll,0,0,660,400,D.maxBytes,true);scroll:SetScrollChild(f.edit)
        f.edit:SetScript('OnEscapePressed',function()f:Hide()end)
        U.Action(f,'Select all',24,526,120,function()f.edit:SetFocus();f.edit:HighlightText()end)
        U.Action(f,'Close',596,526,120,function()f:Hide()end)
    end
    f.edit:SetText(report);f.edit:SetHeight(math.max(400,select(2,report:gsub('\n',''))*15+24))
    U.Show(f);f.edit:SetFocus();f.edit:HighlightText()
end
local baseCommand=SlashCmdList.MAPPERLY
SlashCmdList.MAPPERLY=function(msg)
    local arg=type(msg)=='string' and msg:match('^%s*taintreport%s*(.-)%s*$')
    if arg~=nil then
        if arg=='' then return D.Open() end
        if arg=='previous' then return D.Open(true) end
        A.Print('/mapperly taintreport [previous]');return
    end
    return baseCommand(msg)
end
D.events=CreateFrame('Frame')
local timelineEvents={PLAYER_LOGIN=true,PLAYER_LEVEL_UP=true,PLAYER_SPECIALIZATION_CHANGED=true,EDIT_MODE_LAYOUTS_UPDATED=true,
    QUEST_TURNED_IN=true,PLAYER_REGEN_ENABLED=true,PLAYER_REGEN_DISABLED=true,LUA_WARNING=true}
for event in pairs(timelineEvents) do D.events:RegisterEvent(event) end
for _,event in ipairs({'ADDON_LOADED','ADDON_ACTION_BLOCKED','ADDON_ACTION_FORBIDDEN','PLAYER_LOGOUT'}) do D.events:RegisterEvent(event) end
local function remember(entry)
    D.timeline[#D.timeline+1]=clean(entry)
    if #D.timeline>D.limit then table.remove(D.timeline,1) end
end
function D.MapEvent(action,id)
    remember(text(call(GetTime))..' '..action..' map ID='..text(id)..' '..state())
end

local getSetting=(C_CVar and C_CVar.GetCVar) or GetCVar
local setSetting=(C_CVar and C_CVar.SetCVar) or SetCVar
local restoreLogging
local function startLogging()
    D.taintLog=call(getSetting,'taintLog')
    if text(D.taintLog)=='0' then
        call(setSetting,'taintLog','1')
        D.taintLog=call(getSetting,'taintLog')
        restoreLogging=text(D.taintLog)=='1'
    end
end

local recent={}
local function capture(kind,trigger,detail)
    local db=MapperlyTaintDiagnosticsDB
    if type(db)~='table' then return end
    local now=call(time)
    local row=recent[kind]
    if kind=='blocked' and row and now and row.detail==detail and now>=row.lastTime and now-row.time<5 then
        row.count=row.count+1
        row.lastTime=now
        row.lastEntry=D.entries[#D.entries]
        return
    end
    if type(db[kind])~='table' then db[kind]={} end
    row={time=now,lastTime=now,sessionTime=call(GetTime),trigger=trigger,detail=detail,
        count=1,report=D.Build()}
    recent[kind]=row
    table.insert(db[kind],row)
    if #db[kind]>8 then table.remove(db[kind],1) end
    -- Blizzard can populate the native error list after our event and queue
    -- a second tracker update. Keep both the original and the later evidence.
    if C_Timer and C_Timer.After then
        C_Timer.After(1,function()
            local lines={}
            nativeErrors(lines)
            row.nativeFollowup=clean(table.concat(lines,'\n')):sub(1,D.maxBytes)
        end)
    end
end
D.events:SetScript('OnEvent',function(_,event,addon,fn)
    if event=='ADDON_LOADED' and addon=='Mapperly' then
        if type(MapperlyTaintDiagnosticsDB)~='table' then MapperlyTaintDiagnosticsDB={} end
        recent={}
        startLogging()
        D.ScrollOwner('addon loaded')
        return
    end
    if event=='PLAYER_LOGOUT' then
        MapperlyTaintDiagnosticsDB=type(MapperlyTaintDiagnosticsDB)=='table' and MapperlyTaintDiagnosticsDB or {}
        MapperlyTaintDiagnosticsDB.report=D.Build()
        if restoreLogging and text(call(getSetting,'taintLog'))=='1' then call(setSetting,'taintLog','0') end
        restoreLogging=nil
        return
    end
    if timelineEvents[event] then
        if event=='PLAYER_SPECIALIZATION_CHANGED' and (not readable(addon) or addon~='player') then return end
        local entry=text(call(GetTime))..' '..event..' '..state()
        if event=='PLAYER_LEVEL_UP' then entry=entry..' new level='..text(addon) end
        if event=='QUEST_TURNED_IN' then entry=entry..' quest ID='..text(addon) end
        if event=='LUA_WARNING' then
            if not readable(addon) or type(addon)~='string' or not addon:find('GetAuraDataByIndex',1,true) or not addon:find('Mapperly',1,true) then return end
            entry=entry..'\n'..addon:sub(1,4000)
        end
        D.ScrollOwner(event)
        remember(entry)
        if event=='LUA_WARNING' then capture('aura',event,clean(addon:sub(1,12000)))
        elseif event=='PLAYER_LEVEL_UP' then capture('levels',event,text(addon)) end
        return
    end
    if event~='ADDON_ACTION_BLOCKED' and event~='ADDON_ACTION_FORBIDDEN' then return end
    if not readable(addon) or addon~='Mapperly' then return end
    D.ScrollOwner(event)
    D.total=D.total+1
    local entry=text(call(GetTime))..' '..event..' '..text(fn):sub(1,180)..' '..state()
    entry=entry..'\n'..text(call(debugstack,3,14,0)):sub(1,1800)
    D.entries[#D.entries+1]=clean(entry)
    if #D.entries>D.limit then table.remove(D.entries,1) end
    if text(fn):find('SetPassThroughButtons',1,true) then capture('blocked',event,clean(text(fn):sub(1,180))) end
end)
