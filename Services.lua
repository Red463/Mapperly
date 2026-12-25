local _,A=...
A.ServicePins={}
local signatures={}
function A.LoadServices(map)
    map=map or (A.map and A.map:GetMapID())
    if not map then return end
    local hbd=LibStub('HereBeDragons-2.0',true)
    if not hbd then return end
    local faction=UnitFactionGroup('player')=='Horde' and 'H' or 'A'
    local signature=faction..':'..tostring(hbd.mapData and hbd.mapData[map])
    if A.NPCSightings then signature=signature..':'..tostring(A.db.recordNPCs and A.NPCSightings.revision) end
    if signatures[map]==signature then return end
    local pins={}
    for _,row in ipairs(A.BundledServices or {}) do
        if not row.access or row.access:find(faction,1,true) then
            local seen=row.category=='inn' and A.NPCSightings and A.NPCSightings.Find(row.id,row.y,row.x,row.instance,faction)
            local x,y=hbd:GetZoneCoordinatesFromWorldInstance(seen and seen.worldX or row.y,seen and seen.worldY or row.x,row.instance,map)
            local p={map=map,x=x,y=y,name=row.name,category=row.category,id=row.id,access=row.access,
                description=seen and 'Recorded at your NPC interaction.' or row.source=='Community' and 'Community-reported inn location (approximate).'
                    or 'Bundled Mapperly location (Forever database snapshot).'}
            if p.category=='flight' and A.TransportLinks then p.flightNodeID=A.TransportLinks.IdentifyFlight(row.instance,row.x,row.y) end
            if A.ValidPin(p) then pins[#pins+1]=p end
        end
    end
    A.ServicePins[map]=pins
    if (hbd.mapData and hbd.mapData[map]) or #pins>0 then signatures[map]=signature end
end
function A.PinsForMap(map)
    A.LoadServices(map)
    local pins={};local faction=UnitFactionGroup('player')=='Horde' and 'H' or 'A'
    for _,source in ipairs({A.PlacesForMap(map),A.ServicePins[map] or {},A.SpiritHealerPinsForMap and A.SpiritHealerPinsForMap(map) or {},A.db.observed,A.db.notes}) do
        for _,p in ipairs(source) do
            if A.ValidPin(p) and p.map==map and (not p.access or p.access:find(faction,1,true)) then
                local duplicate=false
                if p.category=='mail' or p.category=='inn' or p.category=='flight' then
                    -- Manual /mapperly pins share the observed list but have no faction access.
                    local discovery=source==A.db.observed and p.access~=nil
                    for _,other in ipairs(pins) do
                        if A.SameServiceLocation(p,other,discovery) then duplicate=true;break end
                    end
                end
                if not duplicate then pins[#pins+1]=p end
            end
        end
    end
    A.ZoneExits.Append(map,pins)
    return pins
end
