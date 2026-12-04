-- Offline exercise of packaged Lua on the repo's WoW frame doubles.
local map=WorldMapFrame;A.map=map;A.footer=CreateFrame('Frame',nil,map)
A.db={reveal=false};A.Print=function() end
local canvas=map:GetCanvas();canvas:SetSize(1002,668)
local mapID,art=1429,2153
map.GetMapID=function() return mapID end
C_Map={GetMapArtID=function() return art end,GetMapArtLayers=function()
    return {{layerWidth=1002,layerHeight=668,tileWidth=256,tileHeight=256}}
end}
local active={}
C_MapExplorationInfo={GetExploredMapTextures=function() return active end}
local function discovered(row)
    for key,id in pairs(A.ElwynnArt.keys) do if row.id==id then
        local w,h,x,y=key:match('^(%d+):(%d+):(%d+):(%d+)$')
        return {textureWidth=tonumber(w),textureHeight=tonumber(h),offsetX=tonumber(x),offsetY=tonumber(y)}
    end end
end
local function pool(...)
    local members={};for _,f in ipairs({...}) do members[f]=true end
    return {EnumerateActive=function() return next,members,nil end,add=function(f) members[f]=true end}
end
local base=CreateFrame('Texture');base:SetAlpha(.8)
local explored=CreateFrame('Texture');explored:SetAlpha(.7)
local detail=CreateFrame('Frame',nil,canvas)
detail.mapID=1429;detail.mapArtID=2153;detail.layerIndex=1;detail.detailTilePool=pool(base)
map.detailLayerPool=pool(detail)
map.GetCanvasContainer=function() return map.ScrollContainer end
map.ScrollContainer.GetCurrentLayerIndex=function() return 1 end
local pin={overlayTexturePool=pool(explored),RefreshOverlays=function() end}
map.EnumeratePinsByTemplate=function(_,k) assert(k=='MapExplorationPinTemplate');return pool(pin):EnumerateActive() end
function hooksecurefunc(o,key,after)
    local before=o[key];o[key]=function(...) before(...);after(...) end
end
map.RefreshDetailLayers=function() end
local function noMove() error('comparison must not move or refresh map layout') end
map.SetMapID=noMove;map.ResetZoom=noMove;A.ApplyLayout=noMove;A.Refresh=noMove
local button,drawn
drawn={}
local create=CreateFrame
CreateFrame=function(kind,...)
    local f=create(kind,...)
    if kind=='FontString' then f.GetStringWidth=function(self) return #self:GetText()*7 end end
    return f
end
map.AddMaskableTexture=function(_,t) drawn[t.texture]=t end
local action=A.CreateMapButton
A.CreateMapButton=function(...) button=action(...);return button end
local function click(mouse) button:GetScript('OnClick')(button,mouse or 'LeftButton') end
local G=A.ElwynnArt.groups
local function tex(row,i)
    return assert(drawn['Interface\\AddOns\\Mapperly\\Media\\ElwynnHD\\'..row.tiles[i or 1][1]])
end
local function sameAlpha(a,b) assert(math.abs(a-b)<.00001) end
A.ElwynnPreview.Attach(map)
assert(button:IsShown() and button:GetText()=='Map art: Stock' and not next(drawn))
click()
assert(button:GetText()=='Map art: HD' and explored:GetAlpha()==0 and base:GetAlpha()==0)
local host=tex(G[1]):GetParent()
assert(host:IsShown() and host:GetParent()==detail and host.mouse==false)
for index,row in ipairs(G) do for i,layout in ipairs(row.tiles) do
    local t=tex(row,i)
    assert(t:IsShown()==(index==1) and t:GetWidth()==layout[4] and t:GetHeight()==layout[5])
    assert(t.point[4]==layout[2] and t.point[5]==-layout[3])
    assert(t.coords[2]==layout[6] and t.coords[4]==layout[7])
end end
-- Discover one patch at a time, including multi-tile patches.
for selected=2,#G do
    active={discovered(G[selected])};pin:RefreshOverlays()
    for index=2,#G do for i in ipairs(G[index].tiles) do
        assert(tex(G[index],i):IsShown()==(index==selected))
    end end
end
active={};A.db.reveal=true;A.RefreshReveal()
for index=2,#G do local t=tex(G[index]);assert(t:IsShown() and t.vertexColor[1]==.65) end
local old=canvas:CreateTexture();old:Show();A.revealTextures={old}
A.RefreshReveal();assert(not old:IsShown())
local fresh=CreateFrame('Texture');fresh:SetAlpha(.45);pin.overlayTexturePool.add(fresh)
pin:RefreshOverlays();assert(fresh:GetAlpha()==0)
local lake,tower
for i=2,#G do
    if G[i].id==5157 then lake=tex(G[i]) elseif G[i].id==5167 then tower=tex(G[i]) end
end
-- A fully explored character still sees the simulated crossing.
for i=2,#G do active[#active+1]=discovered(G[i]) end
for _,alpha in ipairs({0,.35,1}) do
    click('RightButton');sameAlpha(tower:GetAlpha(),alpha)
    assert(tower:IsShown()==(alpha>0) and lake:IsShown() and lake:GetAlpha()==1 and lake.vertexColor[1]==1)
end
click('RightButton');assert(button:GetText()=='Map art: HD' and tower:GetAlpha()==1)
active={};A.db.reveal=false
click('RightButton');click();assert(not host:IsShown() and button:GetText()=='Map art: Stock')
sameAlpha(base:GetAlpha(),.8);sameAlpha(explored:GetAlpha(),.7);sameAlpha(fresh:GetAlpha(),.45)
click('RightButton');mapID=1431;map:RefreshDetailLayers()
assert(not host:IsShown() and not button:IsShown());sameAlpha(base:GetAlpha(),.8)
mapID=1429;art=9999;A.RefreshReveal();assert(not button:IsShown())
art=2153;A.RefreshReveal();assert(button:GetText()=='Map art: Stock')
click();assert(not lake:IsShown() and not tower:IsShown())
canvas:SetSize(501,334);canvas:GetScript('OnSizeChanged')(canvas)
assert(lake.point[4]==211 and lake:GetWidth()==128)
map:Hide();assert(not host:IsShown());sameAlpha(explored:GetAlpha(),.7)
map:Show();assert(button:GetText()=='Map art: Stock' and #active==0 and not A.db.reveal)
