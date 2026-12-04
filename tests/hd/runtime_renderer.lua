local H,T,D=A.HDMaps,A.HDTest,packNamespace.HDData
local f=WorldMapFrame;A.map=f;A.db={reveal=true}
local canvas=f:GetCanvas();canvas:SetSize(1002,668)
local id,art,records,now=1429,2153,{},10
local active,all,named,frames,missing,delay={}, {}, {}, {},nil,false
GetTime=function() return now end;ShowUIPanel=function(x) x:Show() end
local create=CreateFrame
CreateFrame=function(kind,name,...)
 local o=create(kind,name,...);frames[#frames+1]=o;if name then named[name]=o end
 if kind=="Texture" then
  o.SetTexture=function(s,path)
   if missing and type(path)=="string" and path:find(missing,1,true) then return false end
   if type(path)=="string" and path:find("\\HDMaps\\",1,true) then active[s]=true;all[s]=true else active[s]=nil end
   s.texture=path;return true
  end
  o.GetTexture=function(s) return s.texture end;o.IsObjectLoaded=function() return not delay end
 elseif kind=="FontString" then o.GetStringWidth=function(s) return #s:GetText()*6 end
 end;return o
end
local function click(label)
 for _,s in ipairs(frames) do if s.kind=="Button" and s:GetText()==label and s:IsShown() then
  assert(s:IsEnabled(),"disabled "..label);s:GetScript("OnClick")(s,"LeftButton");return s
 end end
 error("missing button "..label)
end
local function pool(parent)
 local used,idle={},{}
 return {EnumerateActive=function() return next,used,nil end,Acquire=function()
 local t=table.remove(idle) or parent:CreateTexture();used[t]=true;return t end,
 ReleaseAll=function() for t in pairs(used) do t:Hide();used[t]=nil;idle[#idle+1]=t end end}
end
local function count(t)local n=0;for _ in pairs(t) do n=n+1 end;return n end
local function poolAlpha(pool,a) for t in pool:EnumerateActive() do assert(t:GetAlpha()==a) end end
local function tex(fragment)
 for t in pairs(active) do if t.texture:find(fragment,1,true) then return t end end;error(fragment)
end
C_Map={GetMapArtID=function() return art end,GetMapInfo=function() return {name="Overview"} end,
 GetMapArtLayers=function()return {{layerWidth=1002,layerHeight=668,tileWidth=256,tileHeight=256}} end,
 GetMapArtLayerTextures=function() return {1,2,3,4,5,6,7,8,9,10,11,12} end}
C_MapExplorationInfo={GetExploredMapTextures=function() return records end}
f.GetMapID=function() return id end;f.GetCanvasContainer=function() return f.ScrollContainer end
f.ScrollContainer.GetCurrentLayerIndex=function() return 1 end
local function mix(o,m)for k,v in pairs(m) do o[k]=v end end
local group={Reset=function() end,AddTexture=function() end,IsFullyLoaded=function() return true end}
local detail=CreateFrame("Frame",nil,canvas);mix(detail,MapCanvasDetailLayerMixin)
detail.detailTilePool=pool(detail);detail.textureLoadGroup=group
detail:SetMapAndLayer(id,1,f);detail:OnUpdate()
f.detailLayerPool={EnumerateActive=function() return next,{[detail]=true},nil end}
local pin=CreateFrame("Frame",nil,canvas);mix(pin,MapExplorationPinMixin)
pin.GetMap=function() return f end;pin.overlayTexturePool=pool(pin);pin.highlightRectPool=pool(pin);pin.textureLoadGroup=group
pin.dataProvider={GetDrawLayer=function() return "ARTWORK",0 end}
f.EnumeratePinsByTemplate=function() return next,{[pin]=true},nil end
f.RefreshDetailLayers=function() detail:SetMapAndLayer(id,1,f);detail:OnUpdate() end
local moved=0
f.SetMapID=function(_,i) moved=moved+1;id=i;art=D.byID[i] and D.byID[i].art or -1;records={};f:RefreshDetailLayers();pin:RefreshOverlays(true) end
function hooksecurefunc(o,k,after)local old=o[k];o[k]=function(...) old(...);after(...) end end
local function tick(dt)
 now=now+dt
 for _,s in ipairs(frames) do
  local update=s:GetScript("OnUpdate")
  if update and s:IsVisible() then update(s,dt) end
 end
 local update=f:GetScript("OnUpdate");if update and f:IsShown() then update(f,dt) end
end
local function normal()
 poolAlpha(pin.overlayTexturePool,1);poolAlpha(detail.detailTilePool,1)
end
H.Attach(f);delay=true;H.Refresh()
assert(H.reason=="Loading HD tiles" and not H.active and not H.open,"Live should load tiles without opening tester")
normal();delay=false;tick(.4)
assert(H.active and H.drawn==30 and not H.open,"deferred tiles should replace native automatically")
for t in pairs(active) do assert(t.texture:find("Interface\\AddOns\\Mapperly_HDMaps\\Media\\HDMaps\\",1,true)==1,"wrong texture owner") end
A.HDOptions.Toggle();assert(not H.active and count(active)==0);normal()
delay=true;A.HDOptions.Toggle();tick(10);assert(H.reason:find("timed out") and count(active)==0);normal()
delay=false;A.HDOptions.Toggle();A.HDOptions.Toggle();assert(H.active);f:Hide();assert(not H.active and count(active)==0);normal()
f:Show();H.Refresh();assert(H.active and not H.open)
-- An unsupported layer or hover-only exploration should yield to Blizzard.
local nativeLayers=C_Map.GetMapArtLayers
C_Map.GetMapArtLayers=function() return {{layerWidth=800,layerHeight=600,tileWidth=256,tileHeight=256}} end
H.Refresh();assert(not H.active and count(active)==0);normal()
local refreshes=0;local reveal=A.RefreshReveal
A.RefreshReveal=function() refreshes=refreshes+1;reveal() end
tick(.4);assert(refreshes==0,"incompatible geometry must not poll the map continuously")
C_Map.GetMapArtLayers=nativeLayers;H.Refresh();assert(H.active)
records={{textureWidth=256,textureHeight=256,offsetX=422,offsetY=332,fileDataIDs={8061956},isShownByMouseOver=true,hitRect={left=0,right=1,top=0,bottom=1}}}
pin:RefreshOverlays(true);assert(not H.active and count(active)==0,"hover-only records must keep native mouseover exploration");normal()
records={};pin:RefreshOverlays(true);assert(H.active)
-- A late provider may appear between frames. Only pending state should poll.
local nativePins=f.EnumeratePinsByTemplate
f.EnumeratePinsByTemplate=function() return next,{},nil end
H.Refresh();assert(not H.active and count(active)==0);normal()
f.EnumeratePinsByTemplate=nativePins;tick(.4);assert(H.active)
local stable=refreshes;tick(.4);assert(refreshes==stable,"stable artwork must stop retrying")
T.Open();assert(H.active and H.id==1429 and H.drawn==30 and T.Report():find("2153"))
local panel=named.MapperlyHDTester;assert(panel:IsShown())
assert(count(active)==30 and tex("5157-"):GetAlpha()==1 and tex("5157-").vertexColor[1]==.65)
A.db.reveal=false;H.Refresh();assert(H.drawn==12)
records={{textureWidth=256,textureHeight=256,offsetX=422,offsetY=332,fileDataIDs={8061956}}}
pin:RefreshOverlays(true);assert(H.drawn==13 and tex("5157-"):GetAlpha()==1);poolAlpha(pin.overlayTexturePool,0)
local function normalPins()
 assert(pin:IsShown());poolAlpha(pin.overlayTexturePool,1);poolAlpha(detail.detailTilePool,1)
end
local route=CreateFrame("Button",nil,canvas);route:SetPoint("TOPLEFT",canvas,100,-300);route:EnableMouse(true)
f.pan={.125,.77};canvas:SetSize(1002*1.375,668*1.375);H.Refresh()
local tower=tex("5167-");assert(tower.point[4]==551*1.375 and tower.point[5]==-292*1.375 and tower:GetWidth()==256*1.375)
assert(tower.parent.mouse==false and route.mouse and route.point[3]==100)
click("Switch to Native");assert(not H.active and count(active)==0);normalPins()
click("Switch to HD");assert(moved==0 and f.pan[1]==.125 and canvas:GetWidth()==1002*1.375)
click("Mode: Live");assert(H.drawn==12);click("Mode: All Hidden");assert(H.drawn==30 and tex("5167-"):GetAlpha()==.35)
click("Mode: All Dimmed (35%)");assert(H.drawn==30 and tex("5167-"):GetAlpha()==1)
click("Patch: Brackwell Pumpkin Patch  >")
click("Tower of Azora  (5167)");click("Others: hidden")
for _,a in ipairs({0,.35,1}) do
 if a~=0 then click(a==.35 and "Selected: 0%" or "Selected: 35%") end
 assert(tex("5167-"):GetAlpha()==a and tex("5157-"):GetAlpha()==1)
end
click("Tile outlines: off");assert(H.outlines)
T.Select(1411);assert(H.mode=="Live" and not H.outlines);click("Mode: Live");click("Mode: All Hidden");click("Mode: All Dimmed (35%)")
local first=H.data.groups[2];click("Patch: "..first.name.."  >");click("Razor Hill  (5362)");click("Others: hidden");click("Selected: 0%")
assert(tex("\\5362\\"):GetAlpha()==.35 and tex("\\5363\\"):GetAlpha()==1)
T.Select(1453);assert(#H.data.groups==1 and H.drawn==12 and count(active)==12)
local cityOK=false;for _,b in ipairs(frames) do if b.kind=="Button" and b:GetText()=="No exploration patches" then assert(not b:IsEnabled());cityOK=true end end;assert(cityOK)
local max=0
for loop=1,3 do for _,d in ipairs(D.list) do
 T.Select(d.id);assert(H.active and count(active)==d.expected and H.mode=="Live" and H.drawn==12,d.name)
 for t in pairs(active) do assert(t.texture:find("\\HDMaps\\"..d.id.."\\",1,true)) end
 max=math.max(max,d.expected)
end end
assert(count(all)==max,"pool grew")
f:SetMapID(1415);assert(not H.active and count(active)==0 and H.reason=="Unsupported map");normalPins()
T.Select(1429);art=999;f:RefreshDetailLayers();assert(not H.active and H.reason=="Art ID mismatch");normalPins()
art=2153;f:RefreshDetailLayers();assert(H.active);click("Switch to Native")
missing="5167-Tower";click("Switch to HD");assert(H.reason:find("Missing texture") and count(active)==0);normalPins()
missing=nil;click("Switch to Native");delay=true;click("Switch to HD");assert(H.reason=="Loading HD tiles");normalPins()
now=now+10;H.Refresh();assert(H.reason:find("timed out") and count(active)==0);normalPins()
delay=false;click("Switch to Native");click("Switch to HD");assert(H.active)
local counter=0;for _,s in ipairs(frames) do if s.kind=="EditBox" and s:GetScript("OnTextChanged") then
 if counter==0 then s:SetText("duro");s:GetScript("OnTextChanged")(s,true);click("Next");assert(H.id==1411);click("Previous");assert(H.id==1411);s:SetText("");s:GetScript("OnTextChanged")(s,true) end
 counter=counter+1 end end
assert(counter==2)
local export=T.Export();local _,untested=export:gsub("Untested","");assert(untested==49)
click("Pass");assert(mark==nil and T.Export():find("Pass"));click("Untested");click("Needs Fix");assert(T.Export():find("Needs Fix"))
for _,e in ipairs(frames) do if e.kind=="EditBox" and e:GetScript("OnEnterPressed") then e:SetText("Road inspected");e:GetScript("OnTextChanged")(e,true) end end
assert(T.Export():find("Needs Fix\tRoad inspected"))
click("Export checklist");assert(named.MapperlyHDCopy:IsShown())
click("Copy diagnostics");assert(T.Report():find("UiMapID 1411"));T.Close()
assert(not H.open and H.active and not H.outlines and H.mode=="Live" and count(active)>0,"tester close must restore saved HD")
A.HDOptions.Toggle();assert(not H.active and A.db.useHDMaps==false);normalPins()
T.Open();assert(H.active and A.db.useHDMaps==false);click("Mode: Live");T.Close()
assert(not H.active and H.mode=="Live" and not A.HDOptions.Enabled() and count(active)==0);normalPins()
T.Open();assert(H.active);f:Hide();assert(not H.open and not panel:IsShown() and count(active)==0);normalPins()
print("PASS native provider rebuilds, Live tint/discovery, per-tile opacity and immediate native restoration.")
print("PASS road scenarios, city controls, comparison without map movement, fractional geometry and mouse passthrough.")
print("PASS all 49 zones three times; bounded pool of "..max.." texture regions; unsupported/art mismatch/missing asset/timeout recovery.")
print("PASS searchable navigation, marks, export and report, 49 initial Untested entries, panel/map close cleanup.")
