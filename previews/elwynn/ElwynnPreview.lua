-- Only loaded by the Elwynn comparison ZIP. Never writes SavedVariables.
local _,A=...
local D=A.ElwynnArt
local P={};A.ElwynnPreview=P
local map,button,host,owner,regions,geometry,hd,road
local muted={}
local watched=setmetatable({},{__mode='k'})
local states={0,.35,1}
local function restore()
    if host then host:Hide() end
    for t,alpha in pairs(muted) do t:SetAlpha(alpha);muted[t]=nil end
end
local function eligible()
    return map and map:IsShown() and map:GetMapID()==D.map and C_Map.GetMapArtID and C_Map.GetMapArtID(D.map)==D.art
end
local function controls(active)
    if not button then return end
    button:SetShown(active)
    if active then
        button:SetText(road and ('HD: Tower '..({'0%','35%','100%'})[road]) or hd and 'Map art: HD' or 'Map art: Stock')
        button.active=hd;button:UpdateVisual()
    end
end
local function reset()
    hd=false;road=nil;restore()
end
local function refresh()
    if map and map:IsShown() then A.RefreshReveal() end
end
local function watch(pin)
    if watched[pin] then return end
    watched[pin]=true
    -- Native exploration updates can rebuild their texture pool after Mapperly
    -- has already handled the exploration event. Run after that rebuild too.
    hooksecurefunc(pin,'RefreshOverlays',function() if hd then refresh() end end)
end
local function native()
    if not (map.detailLayerPool and map.EnumeratePinsByTemplate and C_MapExplorationInfo and
        C_MapExplorationInfo.GetExploredMapTextures) then return end
    local layers=C_Map.GetMapArtLayers(D.map)
    if not layers or #layers~=1 or layers[1].layerWidth~=D.w or layers[1].layerHeight~=D.h
        or map:GetCanvasContainer():GetCurrentLayerIndex()~=1 then return end
    local detail
    for f in map.detailLayerPool:EnumerateActive() do
        if f.mapID==D.map and f.mapArtID==D.art and f.layerIndex==1 and f.detailTilePool then detail=f end
    end
    if not detail then return end
    for pin in map:EnumeratePinsByTemplate('MapExplorationPinTemplate') do
        if pin.overlayTexturePool and pin.RefreshOverlays then watch(pin);return detail,pin end
    end
end
local function prepare(detail)
    if owner~=detail then
        if host then host:Hide() end
        owner=detail
        if not host then
            host=CreateFrame('Frame',nil,detail);host:EnableMouse(false)
            regions={}
        else host:SetParent(detail) end
        host:ClearAllPoints();host:SetAllPoints(detail)
        host:SetFrameLevel(detail:GetFrameLevel());geometry=nil
    end
    local canvas=map:GetCanvas()
    local w,h=canvas:GetWidth(),canvas:GetHeight()
    if w<=0 or h<=0 then return false end
    if geometry and geometry[1]==w and geometry[2]==h then return true end
    -- The native scroll child is in map units. Never use raster pixels as
    -- canvas offsets. Each tile already includes its patch's origin.
    for index,row in ipairs(D.groups) do
        local textures=regions[index] or {};regions[index]=textures
        for i,tile in ipairs(row.tiles) do
            local t=textures[i]
            if not t then
                t=host:CreateTexture(nil,index==1 and 'BACKGROUND' or 'ARTWORK',nil,index==1 and 0 or index-10)
                textures[i]=t
                t:SetTexture('Interface\\AddOns\\Mapperly\\Media\\ElwynnHD\\'..tile[1],nil,nil,'TRILINEAR')
                t:SetTexCoord(0,tile[6],0,tile[7])
                t:SetSnapToPixelGrid(false);t:SetTexelSnappingBias(0)
                if map.AddMaskableTexture then map:AddMaskableTexture(t) end
            end
            t:ClearAllPoints();t:SetPoint('TOPLEFT',host,'TOPLEFT',tile[2]*w/D.w,-tile[3]*h/D.h)
            t:SetSize(tile[4]*w/D.w,tile[5]*h/D.h)
        end
    end
    geometry={w,h};return true
end
local function mute(pool)
    for t in pool:EnumerateActive() do
        if muted[t]==nil then muted[t]=t:GetAlpha() end
        t:SetAlpha(0)
    end
end
-- Called after Mapperly hides its previous reveal textures, before it draws
-- its ordinary dimmed overlays. False always falls through to stock behavior.
function P.Render()
    if not eligible() then reset();controls(false);return false end
    controls(true)
    if not hd then return false end
    local detail,pin=native()
    local explored={}
    if detail then
        for _,v in ipairs(C_MapExplorationInfo.GetExploredMapTextures(D.map) or {}) do
            local key=table.concat({v.textureWidth,v.textureHeight,v.offsetX,v.offsetY},':')
            local id=D.keys[key]
            if not id then detail=nil;break end -- different exploration data: leave it native
            explored[id]=true
        end
    end
    if not detail or not prepare(detail) then
        reset();controls(true)
        A.Print('Elwynn HD unavailable for this art layer. Showing stock.')
        return false
    end
    mute(detail.detailTilePool);mute(pin.overlayTexturePool)
    for index,row in ipairs(D.groups) do
        local alpha,tint=1,1
        if index>1 then
            if road and row.id==5157 then alpha=1
            elseif road and row.id==5167 then alpha=states[road]
            elseif not explored[row.id] then
                -- Match Reveal.lua: unknown areas are either absent or drawn
                -- at full native alpha with a .65 grey vertex tint.
                if A.db.reveal then tint=.65 else alpha=0 end
            end
        end
        for _,t in ipairs(regions[index]) do
            t:SetVertexColor(tint,tint,tint);t:SetAlpha(alpha);t:SetShown(alpha>0)
        end
    end
    host:Show();return true
end
function P.Attach(f)
    if map then return end
    map=f
    button=A.CreateMapButton(A.footer,'Map art: Stock',112,0,function(_,mouse)
        if not eligible() then return end
        if mouse=='RightButton' then
            hd=true;road=(road or 0)+1;if road>3 then road=nil end
        else hd=not hd;road=nil end
        if not hd then restore() end
        refresh()
    end)
    button:RegisterForClicks('LeftButtonUp','RightButtonUp');button:SetSize(122,20)
    button:ClearAllPoints();button:SetPoint('RIGHT',A.footer,'RIGHT',-2,0)
    A.AttachButtonTooltip(button,function()
        return 'Elwynn art comparison\nLeft-click: switch stock / HD\nRight-click: Tower hidden / 35% / full / real exploration\nCrystal Lake stays visible during the road test.'
    end)
    button:Hide()
    f:HookScript('OnHide',function() reset();controls(false) end)
    f:HookScript('OnShow',refresh)
    hooksecurefunc(f,'RefreshDetailLayers',function()
        if hd or eligible() then refresh() else controls(false) end
    end)
    f:GetCanvas():HookScript('OnSizeChanged',function() if hd then refresh() end end)
    refresh()
end
