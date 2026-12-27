local _, A = ...
local media='Interface\\AddOns\\Mapperly\\Media\\Markers\\'
local textures={mail='Mail',inn='Hearthstone',dungeon='Dungeon',raid='Raid',spirithealer='SpiritHealer',flight='FlightMaster',transport='Boat',portal='Portal',border='ZoneExit',notes='Note',quest='Quest',navigation='Destination'}
for key,name in pairs({enemy='Enemy',chest='Chest',poi='POI',scenic='Scenic',building='Building',danger='Danger',camp='Camp',meeting='Meeting',resource='Resource',fishing='Fishing',cave='Cave',travel='Travel'}) do textures['note_'..key]='Note'..name end
local transports={boat='Boat',zeppelin='Zeppelin',airship='Airship'}
function A.SetPinTexture(texture,category,kind,size)
    texture:SetTexCoord(0,1,0,1)
    local name=category=='transport' and transports[kind] or nil
    local directory=media..(size and (size<=24 and 'Small\\' or 'Medium\\') or '')
    if type(texture.SetSnapToPixelGrid)=='function' then texture:SetSnapToPixelGrid(true) end
    if type(texture.SetTexelSnappingBias)=='function' then texture:SetTexelSnappingBias(0) end
    if category=='navigation' and A.RouteStyle and texture:SetTexture(A.RouteStyle.PinTexture(size or 32)) then return end
    if not texture:SetTexture(directory..(name or textures[category] or textures.notes)) then texture:SetTexture('Interface\\Minimap\\Tracking\\Innkeeper') end
end
A.pinPool={}
function A.IsOverviewMap(map)
    local info=C_Map.GetMapInfo and C_Map.GetMapInfo(map)
    local continent=Enum and Enum.UIMapType and Enum.UIMapType.Continent or 2
    return info and type(info.mapType)=='number' and info.mapType<=continent or false
end
-- Register through MapCanvas so the native manager owns layer, scale and position.
-- Raw canvas children are not registered pins and can sit under the detail layers.
MapperlyMapPinMixin={}
local pendingMouseRouting=setmetatable({},{__mode='k'})
function MapperlyMapPinMixin:CheckMouseButtonPassthrough(...)
    -- AcquirePin invokes this native callback after every OnAcquired. Forever
    -- blocks its SetPassThroughButtons calls from addon code during combat.
    -- Defer only our pins; never replace Blizzard's shared mixin or setters.
    if InCombatLockdown and InCombatLockdown() then
        local diagnostics=A.TaintDiagnostics
        if diagnostics then
            diagnostics.pinDeferrals=(diagnostics.pinDeferrals or 0)+1
            diagnostics.lastPinCategory=self.data and self.data.category
        end
        pendingMouseRouting[self]={n=select('#',...),...};return
    end
    pendingMouseRouting[self]=nil
    return MapCanvasPinMixin.CheckMouseButtonPassthrough(self,...)
end
function A.FlushPinMouseRouting()
    if InCombatLockdown and InCombatLockdown() then return end
    for pin,args in pairs(pendingMouseRouting) do
        pendingMouseRouting[pin]=nil
        if pin:GetMap()==A.map and pin:IsShown() then
            pin:CheckMouseButtonPassthrough(unpack(args,1,args.n))
        end
    end
end
local mouseRoutingEvents=CreateFrame('Frame')
mouseRoutingEvents:RegisterEvent('PLAYER_REGEN_ENABLED')
mouseRoutingEvents:SetScript('OnEvent',A.FlushPinMouseRouting)
function MapperlyMapPinMixin:ShouldMouseButtonBePassthrough(button)
    -- Native AcquirePin recalculates this after OnAcquired, including reused pins.
    -- Notes and navigation destinations own right-click; other pins retain map navigation.
    return button=='RightButton' and not (self.data and (self.data.category=='notes' or self.data.category=='navigation'))
end
function MapperlyMapPinMixin:OnLoad()
    self:UseFrameLevelType('PIN_FRAME_LEVEL_AREA_POI')
    self:SetScalingLimits(1,1,1)
    self:RegisterForClicks('LeftButtonUp','RightButtonUp')
end
local function visible(category,overview)
    return A.db.filters[category] and (not overview or A.db.continentFilters[category])
end
function MapperlyMapPinMixin:OnAcquired(data)
    self.data=data
    -- HBD/Gatherly resource nodes use AREA_POI. GOSSIP is the next native tier,
    -- below active quests and group/player arrows, and survives native relayering.
    local overview=A.IsOverviewMap(data.map)
    self:UseFrameLevelType(data.category=='navigation' and 'PIN_FRAME_LEVEL_WAYPOINT_LOCATION' or overview and 'PIN_FRAME_LEVEL_AREA_POI' or 'PIN_FRAME_LEVEL_GOSSIP')
    local destination=data.category=='navigation' and A.RouteStyle
    local size=destination and math.max(20,A.db.iconSize) or A.db.iconSize
    self:SetSize(size,size)
    self:SetPosition(data.x,data.y)
    -- At shared entrances move the art and hit boxes only.
    if destination then
        local dy=size*A.RouteStyle.pinOffset
        self.icon:ClearAllPoints()
        self.icon:SetPoint('TOPLEFT',self,'TOPLEFT',0,dy)
        self.icon:SetPoint('BOTTOMRIGHT',self,'BOTTOMRIGHT',0,dy)
        self:SetHitRectInsets(0,0,-dy,dy)
        self.offsetIcon=true
    elseif data.sharedEntrance and visible('dungeon',overview) and visible('raid',overview) then
        local dx=(data.category=='raid' and .5 or -.5)*A.db.iconSize
        self.icon:ClearAllPoints()
        self.icon:SetPoint('TOPLEFT',self,'TOPLEFT',dx,0)
        self.icon:SetPoint('BOTTOMRIGHT',self,'BOTTOMRIGHT',dx,0)
        self:SetHitRectInsets(dx,-dx,0,0)
        self.offsetIcon=true
    elseif self.offsetIcon then
        self.icon:ClearAllPoints()
        self.icon:SetAllPoints(self)
        self:SetHitRectInsets(0,0,0,0)
        self.offsetIcon=nil
    end
    A.SetPinTexture(self.icon,data.category=='notes' and data.icon or data.category,data.kind,size)
    if A.map.AddMaskableTexture then A.map:AddMaskableTexture(self.icon) end
end
local function tooltip(self)
    if not self.hoverBaseLevel then
        self.hoverBaseLevel=self:GetFrameLevel()
        self:SetFrameLevel(self.hoverBaseLevel+20)
    end
    GameTooltip:SetOwner(self,'ANCHOR_RIGHT')
    GameTooltip:SetText(self.data.entranceTitle or self.data.name)
    if self.data.entranceRows then
        for _,row in ipairs(self.data.entranceRows) do
            GameTooltip:AddDoubleLine(row.name,row.detail,1,1,1,1,.82,0)
        end
    end
    if self.data.category=='dungeon' or self.data.category=='raid' then GameTooltip:Show();return end
    if self.data.category=='flight' then
        if self.flightStatus=='unlocked' then GameTooltip:AddLine('Unlocked on this character',.55,1,.55)
        elseif self.flightStatus=='locked' then GameTooltip:AddLine('Locked — visit this flight master to unlock it.',1,.82,.40,true)
        else GameTooltip:AddLine('Unconfirmed. Open a flight map to record the stops it offers.',.8,.8,.8,true) end
    end
    if self.data.group and self.data.group~='' then GameTooltip:AddLine(self.data.group,1,.82,0) end
    if self.data.description and self.data.description~='' then GameTooltip:AddLine(self.data.description,1,1,1,true) end
    GameTooltip:AddLine(string.format('%.1f, %.1f',self.data.x*100,self.data.y*100),.8,.8,.8)
    if self.data.target then GameTooltip:AddLine('Click to open destination map.') end
    if self.data.category=='notes' then GameTooltip:AddLine('Click to edit; Shift-click to share; right-click to remove.') end
    if self.data.category=='navigation' then GameTooltip:AddLine('Left-click to edit; right-click to stop navigation.') end
    if A.TransportLinks then
        local offers=A.TransportLinks.ForPin(self.data)
        if #offers>0 then
            GameTooltip:AddLine('Click to choose a travel destination.',1,.82,0)
        elseif #A.TransportLinks.ForHover(self.data,offers)>0 then
            GameTooltip:AddLine('Showing direct flight paths. Check available flights with this master.',.65,.81,.88,true)
        end
    end
    GameTooltip:AddLine('Alt-right-click to navigate here.',1,.82,0)
    GameTooltip:Show()
end
local flightBadges={
    unlocked='Interface\\RaidFrame\\ReadyCheck-Ready',
    locked='Interface\\AddOns\\Mapperly\\Media\\Toolbar\\Small\\Lock',
}
function MapperlyMapPinMixin:SetFlightStatus(status)
    self.flightStatus=status
    self.icon:SetDesaturated(status=='locked')
    if status then
        if not self.flightBadge then
            self.flightBadge=self:CreateTexture(nil,'OVERLAY')
            self.flightBadge:SetPoint('BOTTOMRIGHT',self,'BOTTOMRIGHT',1,-1)
            if A.map.AddMaskableTexture then A.map:AddMaskableTexture(self.flightBadge) end
        end
        local size=math.max(9,math.floor(A.db.iconSize*.62+.5))
        self.flightBadge:SetSize(size,size)
        self.flightBadge:SetTexture(flightBadges[status])
        self.flightBadge:Show()
    elseif self.flightBadge then self.flightBadge:Hide() end
    if self.hoverBaseLevel and GameTooltip:IsOwned(self) then tooltip(self) end
end
function A.RefreshFlightPinStates()
    if not A.map or not A.map:IsShown() or not A.Flights then return end
    local discovery
    for _,pin in ipairs(A.pinPool) do
        if pin.data.category=='flight' then
            discovery=discovery or A.Flights.MapDiscovery(A.map:GetMapID())
            pin:SetFlightStatus(discovery(pin.data.flightNodeID))
        end
    end
end
function MapperlyMapPinMixin:OnMouseEnter()
    tooltip(self)
    if A.BoatLinks then A.BoatLinks.Hover(self.data) end
end
function MapperlyMapPinMixin:OnMouseLeave()
    if A.BoatLinks then A.BoatLinks.Clear(self.data) end
    if self.hoverBaseLevel then self:SetFrameLevel(self.hoverBaseLevel);self.hoverBaseLevel=nil end
    GameTooltip:Hide()
end
function MapperlyMapPinMixin:OnReleased()
    pendingMouseRouting[self]=nil
    if self.data and A.BoatLinks then A.BoatLinks.Clear(self.data) end
    if self.hoverBaseLevel then self:SetFrameLevel(self.hoverBaseLevel);self.hoverBaseLevel=nil end
    if GameTooltip:IsOwned(self) then GameTooltip:Hide() end
    if self.flightStatus then self:SetFlightStatus(nil) end
end
function MapperlyMapPinMixin:OnClick(button)
    local p=self.data
    if IsControlKeyDown and IsControlKeyDown() then
        -- Own pins override the native OnClick: explicitly pass ping clicks on.
        local click=MapCanvasMixin and MapCanvasMixin.MouseAction and MapCanvasMixin.MouseAction.Click or 3
        if A.map and A.map.ProcessGlobalPinMouseActionHandlers and A.map:ProcessGlobalPinMouseActionHandlers(click,button) then return end
        if A.map and A.map.ProcessCanvasClickHandlers then A.map:ProcessCanvasClickHandlers(button,p.x,p.y) end
        return
    elseif A.IsWaypointClick and A.IsWaypointClick(button) then
        if A.MarkWaypointHandled then A.MarkWaypointHandled() end
        A.Navigation.ToPin(p.category=='navigation' and A.Navigation.target or p)
    elseif p.category=='navigation' then
        if button=='RightButton' then A.Navigation.Stop() else A.ShowNavigationInput(A.Navigation.target and A.Navigation.target.map,'navigate') end
    elseif button=='LeftButton' and A.TransportLinks and A.TransportLinks.Show(p) then return
    elseif p.target then A.ChangeMap(p.target)
    elseif p.category=='notes' then
        if button=='RightButton' then
            A.RemoveNote(p)
            GameTooltip:Hide()
            A.RefreshPins()
        elseif IsShiftKeyDown() then A.Share(p)
        else A.ShowNote(p.map,p.x,p.y,p,'notes') end
    end
end
-- MapCanvas calls OnMouseLeave on controller-hovered pins inside OnHide,
-- before WorldMap clears its bindings. Use the same template and positioning
-- without registering these buttons in the controller's cursor scan.
local gamepadPins={}
local usingGamepadPins=false
local function gamepadPin(index,data)
    local pin=gamepadPins[index]
    if not pin then
        pin=CreateFrame('Button',nil,A.map:GetCanvas(),'MapperlyMapPinTemplate')
        pin:SetOwningMap(A.map)
        pin:OnLoad()
        pin:SetScript('OnEnter',pin.OnMouseEnter)
        pin:SetScript('OnLeave',pin.OnMouseLeave)
        pin:SetScript('OnClick',pin.OnClick)
        gamepadPins[index]=pin
    end
    pin:OnAcquired(data)
    pin:ApplyCurrentScale()
    pin:CheckMouseButtonPassthrough('RightButton')
    pin:Show()
    return pin
end
function A.ScaleGamepadPins()
    if not usingGamepadPins then return end
    for _,pin in ipairs(A.pinPool) do pin:ApplyCurrentScale() end
end
local function addPin(data)
    local index=#A.pinPool+1
    if usingGamepadPins then A.pinPool[index]=gamepadPin(index,data)
    else A.pinPool[index]=A.map:AcquirePin('MapperlyMapPinTemplate',data) end
end
function A.RefreshPins()
    local diag=A.TaintDiagnostics
    if diag then diag.ScrollOwner('before Mapperly pin refresh') end
    if usingGamepadPins then
        for _,pin in ipairs(A.pinPool) do
            pin:Hide()
            pin:OnReleased()
            pin.data=nil
        end
    elseif #A.pinPool>0 then
        A.map:RemoveAllPinsByTemplate('MapperlyMapPinTemplate')
    end
    usingGamepadPins=A.IsGamepadUI()
    A.pinPool={}
    local map=A.map:GetMapID();if not map then return end
    local list=A.PinsForMap(map)
    local overview=A.IsOverviewMap(map)
    for _,p in ipairs(list) do if p.map==map and visible(p.category,overview) then
            addPin(p)
    end end
    local destination=A.Navigation and A.Navigation.PinForMap(map)
    if destination then addPin(destination) end
    A.RefreshFlightPinStates()
    if diag then diag.ScrollOwner('after Mapperly pin refresh') end
end
function A.Share(p)
    local text=string.format('%s (map %d, %.1f, %.1f)',p.name,p.map,p.x*100,p.y*100)
    if ChatEdit_InsertLink then ChatEdit_InsertLink(text) end
end
