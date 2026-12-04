local f=WorldMapFrame;A.map=f;A.db={reveal=true};A.footer=CreateFrame('Frame',nil,f)
local canvas=f:GetCanvas();canvas:SetSize(1002,668)
local current={}
C_Map={GetMapArtID=function() return 2153 end,GetMapArtLayers=function() return {{layerWidth=1002,layerHeight=668,tileWidth=256,tileHeight=256}} end,
    GetMapArtLayerTextures=function() return {1,2,3,4,5,6,7,8,9,10,11,12} end}
C_MapExplorationInfo={GetExploredMapTextures=function() return current end}
f.GetMapID=function() return 1429 end;f.GetCanvasContainer=function() return f.ScrollContainer end
f.ScrollContainer.GetCurrentLayerIndex=function() return 1 end
local function pool(parent)
    local active,idle={},{}
    return {
        EnumerateActive=function() return next,active,nil end,
        Acquire=function() local t=table.remove(idle) or parent:CreateTexture();active[t]=true;return t end,
        ReleaseAll=function() for t in pairs(active) do t:Hide();active[t]=nil;idle[#idle+1]=t end end
    }
end
local function mix(obj,mixin) for k,v in pairs(mixin) do obj[k]=v end end
local group={Reset=function() end,AddTexture=function() end,IsFullyLoaded=function() return true end}
local detail=CreateFrame('Frame',nil,canvas);mix(detail,MapCanvasDetailLayerMixin)
detail.detailTilePool=pool(detail);detail.textureLoadGroup=group
detail:SetMapAndLayer(1429,1,f);detail:OnUpdate()
f.detailLayerPool={EnumerateActive=function() return next,{[detail]=true},nil end}
local pin=CreateFrame('Frame',nil,canvas);mix(pin,MapExplorationPinMixin)
pin.GetMap=function() return f end;pin.overlayTexturePool=pool(pin);pin.highlightRectPool=pool(pin);pin.textureLoadGroup=group
pin.dataProvider={GetDrawLayer=function() return 'ARTWORK',0 end}
f.EnumeratePinsByTemplate=function() return next,{[pin]=true},nil end
f.RefreshDetailLayers=function() detail:RefreshDetailTiles(f);detail:OnUpdate() end
function hooksecurefunc(o,k,after) local before=o[k];o[k]=function(...) before(...);after(...) end end
local button
local original=A.CreateMapButton
A.CreateMapButton=function(...) button=original(...);return button end
local create=CreateFrame
CreateFrame=function(kind,...)
    local obj=create(kind,...)
    if kind=='FontString' then obj.GetStringWidth=function() return 80 end end
    return obj
end
A.ElwynnPreview.Attach(f)
local function click() button:GetScript('OnClick')(button,'LeftButton') end
local function count(p,alpha)
    local n=0
    for t in p:EnumerateActive() do assert(t:GetAlpha()==alpha);n=n+1 end
    return n
end
local function dimCount()
    local n=0;for _,t in ipairs(A.revealTextures) do if t:IsShown() then n=n+1 end end;return n
end
assert(dimCount()==18 and count(detail.detailTilePool,1)==12)
click();assert(dimCount()==0 and count(detail.detailTilePool,0)==12)
current={{textureWidth=256,textureHeight=256,offsetX=422,offsetY=332,fileDataIDs={8061956}}}
pin:RefreshOverlays(true);assert(count(pin.overlayTexturePool,0)==1)
current[#current+1]={textureWidth=256,textureHeight=256,offsetX=551,offsetY=292,fileDataIDs={999}}
pin:RefreshOverlays(false);assert(count(pin.overlayTexturePool,0)==2)
f:RefreshDetailLayers();assert(count(detail.detailTilePool,0)==12 and count(pin.overlayTexturePool,0)==2)
click();assert(count(detail.detailTilePool,1)==12 and count(pin.overlayTexturePool,1)==2 and dimCount()==16)
