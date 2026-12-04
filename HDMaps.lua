-- Only the displayed map holds file-backed textures. Native providers keep running.
local _,A=...
local H={hd=false,mode="Live",alpha=0,others=false,outlines=false,drawn=0};A.HDMaps=H
local map,host,owner,loaded,w,h,used,started,failure,retry
local regions,boxes,muted={},{},{}
local watched=setmetatable({},{__mode="k"})
local function unmute()
    for t,a in pairs(muted) do t:SetAlpha(a);muted[t]=nil end
end
local function drop()
    if retry then retry:Hide() end
    if host then host:Hide() end
    unmute()
    for i=1,used or 0 do regions[i]:Hide();regions[i]:SetTexture(nil);if boxes[i] then boxes[i]:Hide() end end
    loaded=nil;used=0;started=nil;w=nil;h=nil
end
local function clearSim() H.mode="Live";H.patch=nil;H.alpha=0;H.others=false;H.outlines=false end
function H.Refresh() if map and map:IsShown() and A.db then A.RefreshReveal() end end
function H.UsePreference()
    H.hd=A.HDOptions.Enabled();failure=nil;clearSim()
end
function H.Stop()
    H.open=false;H.UsePreference();drop();H.reason=nil;H.drawn=0;H.active=false
    H.Refresh()
end
function H.Toggle() H.hd=not H.hd;failure=nil;H.Refresh() end
local function mute(pool)
    for t in pool:EnumerateActive() do if muted[t]==nil then muted[t]=t:GetAlpha() end;t:SetAlpha(0) end
end
local function outline(i,t)
    if not boxes[i] then
        local b=CreateFrame("Frame",nil,host);b:EnableMouse(false);b:SetFrameLevel(host:GetFrameLevel())
        for _,e in ipairs({{"TOPLEFT","TOPRIGHT"},{"BOTTOMLEFT","BOTTOMRIGHT"},{"TOPLEFT","BOTTOMLEFT"},{"TOPRIGHT","BOTTOMRIGHT"}}) do
            local line=b:CreateTexture(nil,"OVERLAY",nil,7);line:SetColorTexture(.2,1,.9,.9)
            line:SetPoint(e[1],b,e[1]);line:SetPoint(e[2],b,e[2])
            if e[1]:sub(1,3)==e[2]:sub(1,3) then line:SetHeight(1) else line:SetWidth(1) end
        end
        boxes[i]=b
    end
    local b=boxes[i];b:SetFrameLevel(host:GetFrameLevel());b:ClearAllPoints();b:SetAllPoints(t);b:Show()
end
local function layers(d)
    local layers=C_Map.GetMapArtLayers and C_Map.GetMapArtLayers(d.id)
    if not layers or not layers[1] then return end
    if #layers~=1 or layers[1].layerWidth~=1002 or layers[1].layerHeight~=668 or
        map:GetCanvasContainer():GetCurrentLayerIndex()~=1 then return nil,nil,"Unsupported map layer" end
    if not map.detailLayerPool then return end
    local detail
    for f in map.detailLayerPool:EnumerateActive() do
        if f.mapID==d.id and f.mapArtID==d.art and f.layerIndex==1 and f.detailTilePool then detail=f;break end
    end
    if not detail then return end
    for pin in map:EnumeratePinsByTemplate("MapExplorationPinTemplate") do
        if pin.overlayTexturePool and pin.RefreshOverlays then
            if not watched[pin] then
                watched[pin]=true
                hooksecurefunc(pin,"RefreshOverlays",function() if H.open or A.HDOptions.Enabled() then H.Refresh() end end)
            end
            return detail,pin
        end
    end
end
local function prepare(d,detail)
    if not host then host=CreateFrame("Frame",nil,detail);host:EnableMouse(false);host:Hide() end
    if owner~=detail then
        drop();owner=detail;host:SetParent(detail);host:ClearAllPoints();host:SetAllPoints(detail)
    end
    host:SetFrameLevel(detail:GetFrameLevel())
    local cw,ch=map:GetCanvas():GetWidth(),map:GetCanvas():GetHeight()
    if cw<=0 or ch<=0 then return false,"Waiting for map canvas" end
    if loaded~=d then
        drop();loaded=d;started=GetTime()
        for _,g in ipairs(d.groups) do for _,tile in ipairs(g.tiles) do
            used=used+1;local t=regions[used]
            if not t then
                t=host:CreateTexture(nil,"BACKGROUND");regions[used]=t
                t:SetSnapToPixelGrid(false);t:SetTexelSnappingBias(0)
                if map.AddMaskableTexture then map:AddMaskableTexture(t) end
            end
            local ok=t:SetTexture("Interface\\AddOns\\Mapperly_HDMaps\\"..tile[1],nil,nil,"TRILINEAR")
            if ok==false or not t:GetTexture() then failure="Missing texture: "..tile[1];return false,failure end
            t:SetTexCoord(0,tile[6],0,tile[7])
        end end
    end
    if cw~=w or ch~=h then
        w,h=cw,ch;local i=0
        for _,g in ipairs(d.groups) do for _,tile in ipairs(g.tiles) do
            i=i+1;local t=regions[i];t:ClearAllPoints();t:SetPoint("TOPLEFT",host,"TOPLEFT",tile[2]*w/1002,-tile[3]*h/668)
            t:SetSize(tile[4]*w/1002,tile[5]*h/668)
        end end
    end
    if started then
        for i=1,used do if not regions[i]:IsObjectLoaded() then
            if GetTime()-started>8 then failure="Load timed out: "..tostring(regions[i]:GetTexture());return false,failure end
            return false,"Loading HD tiles"
        end end
        started=nil
    end
    return true
end
local function fallback(msg,keep,again)
    H.reason=msg;H.drawn=0;H.active=false
    if not keep then drop() else unmute();if host then host:Hide() end end
    if retry then retry:SetShown(again==true) end
    return false
end
function H.Render()
    if not A.HDData or not map or not map:IsShown() then return false end
    if not H.open then H.hd=A.HDOptions.Enabled() end
    local id=map:GetMapID();local art=id and C_Map.GetMapArtID and C_Map.GetMapArtID(id);local d=A.HDData.byID[id]
    if id~=H.id or art~=H.art then drop();failure=nil;clearSim();H.id=id;H.art=art end
    H.data=d
    if not d then return fallback("Unsupported map") end
    if art~=d.art then return fallback("Art ID mismatch") end
    if not H.hd then return fallback("Native selected") end
    if failure then return fallback(failure) end
    local detail,pin,why=layers(d)
    if not detail then return fallback(why or "Waiting for native layer/provider",false,not why) end
    local exp,order={},{}
    if H.mode=="Live" and #d.groups>1 then
        if not C_MapExplorationInfo or not C_MapExplorationInfo.GetExploredMapTextures then return fallback("Exploration API unavailable") end
        local records=C_MapExplorationInfo.GetExploredMapTextures(id) or {}
        for i,v in ipairs(records) do
            if v.isShownByMouseOver then return fallback("Native mouseover exploration") end
            local k=table.concat({v.textureWidth,v.textureHeight,v.offsetX,v.offsetY},":")
            local pid=d.byFile[v.fileDataIDs and v.fileDataIDs[1]] or d.keys[k]
            if not pid then return fallback("Unknown native exploration record "..k) end
            exp[pid]=true;order[pid]=i+(v.isDrawOnTopLayer and 10000 or 0)
        end
    end
    local ready,reason=prepare(d,detail);if not ready then return fallback(reason,reason=="Loading HD tiles",reason=="Loading HD tiles" or reason=="Waiting for map canvas") end
    -- Native enumeration order and its top-layer flag take priority in Live.
    -- All other groups retain the supplied reference compositor's order.
    local sorted,rank={},{}
    for i=2,#d.groups do sorted[#sorted+1]=d.groups[i].id end
    table.sort(sorted,function(a,b)
        if order[a]~=order[b] then return (order[a] or -1)<(order[b] or -1) end
        return a<b
    end)
    for i,pid in ipairs(sorted) do rank[pid]=i-1 end
    mute(detail.detailTilePool);mute(pin.overlayTexturePool)
    local n,drawn=0,0
    for _,g in ipairs(d.groups) do
        local a,tint=1,1;local layer,sub="BACKGROUND",-7
        if g.id~=0 then
            local r=rank[g.id];layer=r<16 and "BORDER" or "ARTWORK";sub=(r%16)-8
            if H.mode=="All Hidden" then a=0 elseif H.mode=="All Dimmed" then a=.35
            elseif H.mode=="Patch" then a=g.id==H.patch and H.alpha or (H.others and 1 or 0)
            elseif H.mode=="Live" and not exp[g.id] then
                if A.db.reveal and A.MapReveal and A.MapReveal[d.art] and A.MapReveal[d.art][g.key] then tint=.65 else a=0 end
            end
        end
        for _ in ipairs(g.tiles) do
            n=n+1;local t=regions[n];t:SetDrawLayer(layer,sub);t:SetAlpha(a);t:SetVertexColor(tint,tint,tint);t:SetShown(a>0)
            if a>0 then drawn=drawn+1 end
            if H.outlines and a>0 then outline(n,t) elseif boxes[n] then boxes[n]:Hide() end
        end
    end
    retry:Hide();host:Show();H.reason=nil;H.active=true;H.drawn=drawn
    return true
end
function H.Attach(f)
    if map or not A.HDData then return end;map=f
    retry=CreateFrame("Frame",nil,f);retry:Hide()
    local elapsed=0
    retry:SetScript("OnUpdate",function(_,dt)
        elapsed=elapsed+dt
        if elapsed>=.18 then elapsed=0;H.Refresh() end
    end)
    f:HookScript("OnHide",function()
        if H.open then A.HDTest.Close() else H.Stop() end
    end)
    -- Map.lua already refreshes on show, map changes, and canvas size changes.
    hooksecurefunc(f,"RefreshDetailLayers",function()
        if H.open or A.HDOptions.Enabled() then H.Refresh() end
    end)
end
