local _, A = ...
local ringTexture = 'Interface\\AddOns\\Mapperly\\Media\\PlayerLocationRing'
local ping

local function isMapCoordinate(value)
    return not (issecretvalue and issecretvalue(value)) and type(value)=='number' and value>=0 and value<=1
end

local function playerPosition(mapID)
    local position = C_Map.GetPlayerMapPosition(mapID, 'player')
    if not position then return end
    local x, y = position:GetXY()
    if isMapCoordinate(x) and isMapCoordinate(y) then return x, y end
end

local function draw(frame, x, y)
    local canvas = frame:GetParent()
    frame:ClearAllPoints()
    frame:SetPoint('CENTER', canvas, 'TOPLEFT', x*canvas:GetWidth(), -y*canvas:GetHeight())

    -- Keep the rings a consistent size as the map canvas zooms.
    local unit = UIParent:GetEffectiveScale()/canvas:GetEffectiveScale()
    local phase = (frame.elapsed % frame.pulseDuration)/frame.pulseDuration
    local size = (58 + 100*phase*(2-phase))*unit
    frame.centerRing:SetSize(50*unit, 50*unit)
    frame.centerRing:SetAlpha(math.min(1, (frame.duration-frame.elapsed)/.3))
    frame.pulseRing:SetSize(size, size)
    frame.pulseRing:SetAlpha(1-phase)
end

local function update(frame, elapsed)
    frame.elapsed = frame.elapsed + elapsed
    if frame.elapsed >= frame.duration or A.map:GetMapID() ~= frame.mapID then
        frame:Hide()
        return
    end
    local x, y = playerPosition(frame.mapID)
    if x then draw(frame, x, y) else frame:Hide() end
end

function A.StopPlayerLocationPing()
    if ping then ping:Hide() end
end

function A.StartPlayerLocationPing(mapID)
    A.StopPlayerLocationPing()
    if C_Map.GetMapDisplayInfo and C_Map.GetMapDisplayInfo(mapID) then return end
    local x, y = playerPosition(mapID)
    if not x then return end

    local canvas = A.map:GetCanvas()
    if not ping then
        ping = CreateFrame('Frame', nil, canvas)
        ping:SetSize(1, 1)
        ping:EnableMouse(false)
        ping.centerRing = ping:CreateTexture(nil, 'OVERLAY', nil, 1)
        ping.pulseRing = ping:CreateTexture(nil, 'OVERLAY')
        for _, ring in ipairs({ping.centerRing, ping.pulseRing}) do
            ring:SetTexture(ringTexture)
            ring:SetPoint('CENTER')
        end
        ping:SetScript('OnUpdate', update)
    end
    local manager = A.map:GetPinFrameLevelsManager()
    local level = manager and manager:GetValidFrameLevel('PIN_FRAME_LEVEL_GROUP_MEMBER') or canvas:GetFrameLevel()
    ping:SetFrameLevel(level+1)
    ping.mapID, ping.elapsed = mapID, 0
    ping.pulseDuration = A.db.locationPingDuration
    ping.duration = ping.pulseDuration*A.db.locationPingCount
    local color = A.db.locationPingColor
    local r, g, b = 1, 1, 1
    if color then r, g, b = unpack(color) end
    for _, ring in ipairs({ping.centerRing, ping.pulseRing}) do
        ring:SetDesaturated(color~=nil)
        ring:SetVertexColor(r, g, b)
    end
    draw(ping, x, y)
    ping:Show()
    return true
end
