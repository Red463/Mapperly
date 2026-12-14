-- Session-only manual checklist. No SavedVariables or exploration writes.
local _,A=...
local H,U=A.HDMaps,A.Dialogs
local T={marks={}};A.HDTest=T
local f,search,scroll,child,summary,status,compare,mode,patch,state,other,outline,note,counter,previous,nextButton
local rows,filtered={},{}
local modes={"Live","All Hidden","All Dimmed","All Revealed"}
local sync,relist
local shownID,copyWindow,copyBox,picker,pickScroll,pickChild,lastSignature
local choices={}
local function mark(id)
    if not T.marks[id] then T.marks[id]={status="Untested",note=""} end
    return T.marks[id]
end
local function clean(s) return (s or ""):gsub("[%c]"," ") end
local function current() return A.HDData and A.map and A.HDData.byID[A.map:GetMapID()] end
local function patches(d)
    local out={}
    if d then for _,g in ipairs(d.groups) do if g.id~=0 and #g.tiles>0 then out[#out+1]=g end end end
    return out
end
local function selected(d)
    local p=patches(d)
    for i,g in ipairs(p) do if H.patch==g.id then return g,i,p end end
    return p[1],1,p
end
local function showMode(m)
    H.mode=m;H.hd=true
    if m=="Patch" then local g=selected(current());H.patch=g and g.id end
    H.Refresh();sync()
end
local function identify(d) return d and d.name or (C_Map.GetMapInfo and (C_Map.GetMapInfo(A.map:GetMapID()) or {}).name) or "Unsupported map" end
function T.Report()
    local d=current();local g=d and selected(d)
    return table.concat({"Mapperly HD Maps / 1.60.1.70959",identify(d),
        "UiMapID "..tostring(H.id).."   UiMapArtID "..tostring(H.art).."   Expected "..tostring(d and d.art or "-"),
        "Requested "..(H.hd and "HD" or "Native").."   Display "..(H.active and "HD" or "Native").."   Mode "..H.mode,
        "Overlay "..(g and (g.id.." "..g.name) or "-").."   Patch opacity "..math.floor(H.alpha*100+.5).."%   Others "..(H.others and "revealed" or "hidden"),
        "HD tiles drawn "..H.drawn.." / "..(d and d.expected or 0).."   Outlines "..(H.outlines and "on" or "off"),
        "Fallback "..(H.reason or "none"),"Review "..(d and mark(d.id).status or "-").."   Note "..(d and clean(mark(d.id).note) or "")},"\n")
end
function T.Export()
    local out={"Continent\tMap\tUiMapID\tUiMapArtID\tReview\tNote"}
    for _,d in ipairs(A.HDData.list) do local r=mark(d.id);out[#out+1]=table.concat({d.continent,d.name,d.id,d.art,r.status,clean(r.note)},"\t") end
    return table.concat(out,"\n")
end
local function copy(s)
    if not copyWindow then
        copyWindow=U.ToolWindow("MapperlyHDCopy","Copy preview text","Ctrl+C to copy the selected text",388,265)
        local sc=CreateFrame("ScrollFrame",nil,copyWindow,"UIPanelScrollFrameTemplate")
        sc:SetPoint("TOPLEFT",14,-54);sc:SetSize(336,193)
        copyBox=CreateFrame("EditBox",nil,sc);copyBox:SetMultiLine(true);copyBox:SetWidth(330);copyBox:SetHeight(193)
        copyBox:SetFontObject(GameFontHighlightSmall);copyBox:SetAutoFocus(false);sc:SetScrollChild(copyBox)
        copyBox:SetScript("OnEscapePressed",function() copyWindow:Hide() end)
        copyWindow:HookScript("OnHide",function() copyBox:ClearFocus() end)
    end
    copyWindow:ClearAllPoints();copyWindow:SetPoint("CENTER",UIParent);copyWindow:Show();copyWindow:Raise()
    copyBox:SetText(s);copyBox:SetFocus();copyBox:HighlightText()
end
local function ensureMapOpen()
    if A.map:IsShown() then return true end
    if A.IsGamepadUI() then A.Print("Open the world map with your controller first.");return false end
    ShowUIPanel(A.map)
    return A.map:IsShown()
end
function T.Select(id)
    if not A.HDData or not A.HDData.byID[id] then return end
    if InCombatLockdown and InCombatLockdown() then A.Print("Choose a preview map after combat.");return end
    if not ensureMapOpen() then return end
    if A.map:GetMapID()~=id then A.map:SetMapID(id) end
    H.Refresh();sync()
end
local function step(delta)
    local at
    for i,d in ipairs(filtered) do if d.id==A.map:GetMapID() then at=i;break end end
    if #filtered>0 then T.Select(filtered[((at or (delta>0 and 0 or 1))-1+delta)%#filtered+1].id) end
end
local function action(parent,title,x,y,w,fn,h)
    local b=U.Action(parent,title,x,y,w,fn);b:SetHeight(h or 23);return b
end
relist=function()
    local q=(search:GetText() or ""):lower();filtered={};lastSignature=nil;local continent,y=nil,0
    for _,d in ipairs(A.HDData.list) do
        local row=rows[d.id];row:Hide();row.heading:Hide()
        if d.name:lower():find(q,1,true) or d.continent:lower():find(q,1,true) or tostring(d.id)==q then
            filtered[#filtered+1]=d
            if continent~=d.continent then
                row.heading:ClearAllPoints();row.heading:SetPoint("TOPLEFT",child,"TOPLEFT",2,-y);row.heading:Show()
                continent=d.continent;y=y+17
            end
            row:ClearAllPoints();row:SetPoint("TOPLEFT",child,"TOPLEFT",1,-y);row:Show();row.offset=y;y=y+22
        end
    end
    child:SetHeight(math.max(1,y));scroll:SetVerticalScroll(0);shownID=nil;sync()
end
sync=function()
    if not f or not H.open then return end
    local id=A.map:GetMapID();local d=A.HDData.byID[id]
    local sig=table.concat({tostring(id),tostring(H.art),tostring(H.hd),H.mode,tostring(H.patch),H.alpha,tostring(H.others),
        tostring(H.outlines),H.drawn,tostring(H.reason),tostring(H.active),d and mark(id).status or ""},"|")
    if lastSignature==sig then return end;lastSignature=sig
    local g=selected(d)
    local i=0;for index,m in ipairs(A.HDData.list) do if m==d then i=index;break end end
    counter:SetText((i>0 and i or "-").." of "..#A.HDData.list);previous:SetEnabled(#filtered>0);nextButton:SetEnabled(#filtered>0)
    compare:SetText(H.hd and "Switch to Native" or "Switch to HD")
    compare:SetEnabled(d~=nil and H.art==d.art)
    mode:SetText("Mode: "..H.mode..(H.mode=="All Dimmed" and " (35%)" or ""))
    mode:SetEnabled(g~=nil);patch:SetEnabled(g~=nil);state:SetEnabled(g~=nil);other:SetEnabled(g~=nil)
    patch:SetText(g and ("Patch: "..g.name.."  >") or "No exploration patches")
    state:SetText("Selected: "..math.floor(H.alpha*100+.5).."%")
    other:SetText("Others: "..(H.others and "revealed" or "hidden"))
    outline:SetText("Tile outlines: "..(H.outlines and "on" or "off"));outline:SetEnabled(d~=nil)
    summary:SetText(identify(d).."  |  Map "..tostring(id).."  /  Art "..tostring(H.art or "-").."\nOverlay "..(g and g.id or "-").."   |   HD tiles "..H.drawn.." of "..(d and d.expected or 0))
    status:SetText((H.active and "HD" or "Native").."  |  "..(H.reason or "Ready")..(d and ("  |  "..mark(id).status) or ""))
    if shownID~=id then
        if picker then picker:Hide() end
        if shownID and rows[shownID] then rows[shownID]:SetText(A.HDData.byID[shownID].name) end
        shownID=id;note:SetText(d and mark(id).note or "");note:ClearFocus()
        if d then local r=rows[id];r:SetText("> "..d.name)
            if r:IsShown() then local y=scroll:GetVerticalScroll() or 0
                if r.offset<y or r.offset+22>y+108 then scroll:SetVerticalScroll(math.max(0,r.offset-40)) end
            end
        end
    end
end
function T.Close()
    if picker then picker:Hide() end
    lastSignature=nil
    if copyWindow then copyWindow:Hide() end
    H.Stop()
    if f and f:IsShown() then f:Hide() end
end
local function make()
    f=U.ToolWindow("MapperlyHDTester","HD map tester","Local preview  /  49 maps",316,493)
    f:Hide()
    search=U.Input(f,15,48,286,22,60);search:SetScript("OnEscapePressed",function(s) s:ClearFocus() end)
    local hint=U.Label(f,"Search zone, city, continent or map ID",20,53,"GameFontDisableSmall")
    search:SetScript("OnTextChanged",function(s) hint:SetShown(s:GetText()=="");relist() end)
    scroll=CreateFrame("ScrollFrame",nil,f,"UIPanelScrollFrameTemplate");scroll:SetPoint("TOPLEFT",12,-74);scroll:SetSize(265,108)
    child=CreateFrame("Frame",nil,scroll);child:SetSize(264,1);scroll:SetScrollChild(child)
    for _,d in ipairs(A.HDData.list) do
        local id=d.id;local row=action(child,d.name,1,0,260,function() T.Select(id) end,21);rows[id]=row
        row.heading=U.Label(child,d.continent,0,0,"GameFontNormalSmall")
    end
    previous=action(f,"Previous",12,187,96,function() step(-1) end);counter=U.Label(f,"",125,194,"GameFontNormalSmall")
    nextButton=action(f,"Next",207,187,96,function() step(1) end)
    compare=action(f,"Switch to Native",12,216,142,function() H.Toggle();sync() end)
    outline=action(f,"Tile outlines",159,216,144,function() H.outlines=not H.outlines;H.hd=true;H.Refresh();sync() end)
    mode=action(f,"Mode",12,244,291,function()
        local i=0;for n,m in ipairs(modes) do if H.mode==m then i=n end end;showMode(modes[i%#modes+1])
    end)
    patch=action(f,"Patch",12,271,291,function()
        if picker and picker:IsShown() then picker:Hide();return end
        if not picker then
            picker=U.Card(f,8,64,300,204);picker:EnableMouse(true);picker:SetFrameLevel(f:GetFrameLevel()+60)
            U.Label(picker,"Choose an exploration patch",8,7,"GameFontNormalSmall")
            action(picker,"Close",241,2,54,function() picker:Hide() end,19)
            pickScroll=CreateFrame("ScrollFrame",nil,picker,"UIPanelScrollFrameTemplate")
            pickScroll:SetPoint("TOPLEFT",6,-25);pickScroll:SetSize(263,172)
            pickChild=CreateFrame("Frame",nil,pickScroll);pickChild:SetSize(261,1);pickScroll:SetScrollChild(pickChild)
        end
        for _,b in ipairs(choices) do b:Hide() end
        local p=patches(current())
        for i,g in ipairs(p) do
            local b=choices[i]
            if not b then
                local idx=i
                b=action(pickChild,"Choose",0,(i-1)*22,259,function()
                    H.patch=choices[idx].overlay;picker:Hide();showMode("Patch")
                end,21);choices[i]=b
            end
            b.overlay=g.id;b:SetText(g.name.."  ("..g.id..")");b:Show()
        end
        pickChild:SetHeight(math.max(1,#p*22));pickScroll:SetVerticalScroll(0);picker:Show();picker:Raise()
    end)
    state=action(f,"Selected",12,298,142,function() H.alpha=H.alpha==0 and .35 or H.alpha==.35 and 1 or 0;showMode("Patch") end)
    other=action(f,"Others",159,298,144,function() H.others=not H.others;showMode("Patch") end)
    summary=U.Label(f,"",12,328,"GameFontHighlightSmall");summary:SetWidth(291);summary:SetJustifyH("LEFT")
    status=U.Label(f,"",12,358,"GameFontNormalSmall");status:SetWidth(291);status:SetHeight(29);status:SetJustifyH("LEFT")
    for i,s in ipairs({"Pass","Needs Fix","Untested"}) do
        local label=s;action(f,s,12+(i-1)*98,389,95,function() local d=current();if d then mark(d.id).status=label;sync() end end)
    end
    U.Label(f,"Note",12,427,"GameFontNormalSmall");note=U.Input(f,52,418,248,23,120)
    note:SetScript("OnTextChanged",function(s,user) if user and current() then mark(current().id).note=clean(s:GetText()) end end)
    note:SetScript("OnEnterPressed",function(s) s:ClearFocus() end);note:SetScript("OnEscapePressed",function(s) s:ClearFocus() end)
    action(f,"Copy diagnostics",12,449,142,function() copy(T.Report()) end)
    action(f,"Export checklist",159,449,144,function() copy(T.Export()) end)
    U.Label(f,"Session only. Export before reloading or logging out.",12,477,"GameFontDisableSmall")
    f:SetScript("OnHide",function() if H.open then T.Close() end end)
    local elapsed=0
    f:SetScript("OnUpdate",function(_,dt)
        elapsed=elapsed+dt;if elapsed<.18 then return end;elapsed=0
        local id=A.map:GetMapID();local art=id and C_Map.GetMapArtID and C_Map.GetMapArtID(id)
        if id~=H.id or art~=H.art then H.Refresh() end
        sync()
    end)
end
function T.Open()
    if not A.HDData then A.Print("Install and enable Mapperly HD Maps to use HD maps.");return end
    if InCombatLockdown and InCombatLockdown() then A.Print("Open the HD tester after combat.");return end
    if not A.map then A.AttachMap() end
    if not A.map then A.Print("Open the world map once, then use /mapperly hdtest.");return end
    if not ensureMapOpen() then return end
    if not f then make() end
    if not H.open then H.hd=true end
    H.open=true
    local scale=math.min(1,(UIParent:GetHeight()-12)/493,(UIParent:GetWidth()-12)/316)
    f:SetScale(scale);f:ClearAllPoints()
    local ratio=A.map:GetEffectiveScale()/UIParent:GetEffectiveScale()
    local right=UIParent:GetWidth()-(A.map:GetRight() or 0)*ratio
    local left=(A.map:GetLeft() or 0)*ratio
    if right>=316*scale or right>=left then f:SetPoint("TOPLEFT",A.map,"TOPRIGHT",4,0)
    else f:SetPoint("TOPRIGHT",A.map,"TOPLEFT",-4,0) end
    f:Show();f:Raise();H.Refresh();relist()
end
