local _,A=...

-- Small bundled catalogue: project on demand so late-loaded map geometry can
-- recover without a stale cache. Unknown graveyard eligibility is not a filter.
function A.SpiritHealerPinsForMap(map)
    local pins={}
    if not map then return pins end
    local hbd=LibStub('HereBeDragons-2.0',true)
    for _,row in ipairs(A.SpiritHealerData and A.SpiritHealerData.locations or {}) do
        local x,y
        if row.mapID==map then
            x,y=row.x,row.y
        elseif hbd then
            local east,north,instance=row.worldX,row.worldY,row.instance
            if not east and row.mapID and hbd.GetWorldCoordinatesFromZone then
                east,north,instance=hbd:GetWorldCoordinatesFromZone(row.x,row.y,row.mapID)
            end
            if east and north and instance then
                x,y=hbd:GetZoneCoordinatesFromWorldInstance(east,north,instance,map)
            end
        end
        local pin={map=map,x=x,y=y,name=row.name,category='spirithealer',id=row.id,
            description='Speak to the spirit healer while you are a ghost to return to life.'}
        if A.ValidPin(pin) then pins[#pins+1]=pin end
    end
    return pins
end
