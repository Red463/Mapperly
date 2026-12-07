local _, A = ...
local Z = {}
A.ZoneExits = Z

local function distanceSquared(bounds, a, b)
    local dx = (a.x - b.x) * bounds.width
    local dy = (a.y - b.y) * bounds.height
    return dx * dx + dy * dy
end

function Z.Append(map, pins)
    local maps = A.CrossingData and A.CrossingData.maps or {}
    local bounds = maps[map]
    local exits = {}
    for _, row in ipairs(A.ZoneExitLocations[map] or {}) do
        local target = row[1]
        exits[#exits + 1] = {
            map = map, x = row[2] / 100, y = row[3] / 100, target = target,
            category = 'border', name = 'Exit to ' .. maps[target].name, description = row[4],
        }
    end

    local native = {}
    for _, link in ipairs(C_Map.GetMapLinksForMap and C_Map.GetMapLinksForMap(map) or {}) do
        if link.position and link.linkedUiMapID ~= map then
            local x, y = link.position:GetXY()
            local pin = {map = map, x = x, y = y, target = link.linkedUiMapID,
                category = 'border', name = link.name or 'Zone exit'}
            if A.ValidPin(pin) then
                -- Match within one approach. Two passes to the same zone can be far apart.
                local nearest, best
                for _, exit in ipairs(exits) do
                    if exit.target == pin.target then
                        local d = distanceSquared(bounds, pin, exit)
                        if d <= 100^2 and (not best or d < best) then
                            nearest, best = exit, d
                        end
                    end
                end
                if nearest then
                    if not nearest.native or best < nearest.offset then
                        pin.description = nearest.description
                        pin.name = link.name or nearest.name
                        nearest.native, nearest.offset = pin, best
                    end
                else
                    local duplicate = false
                    for _, other in ipairs(native) do
                        if other.target == pin.target and (pin.target or other.name == pin.name)
                            and ((bounds and distanceSquared(bounds, pin, other) <= 8^2)
                                or (pin.x == other.x and pin.y == other.y)) then
                            duplicate = true
                            break
                        end
                    end
                    if not duplicate then native[#native + 1] = pin end
                end
            end
        end
    end
    for _, exit in ipairs(exits) do pins[#pins + 1] = exit.native or exit end
    for _, pin in ipairs(native) do pins[#pins + 1] = pin end
end
