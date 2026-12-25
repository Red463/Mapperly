local _,A=...
-- Client tables include unopened raids. Add instance IDs only after a
-- confirmed Forever opening (see Data/SOURCES.md).
local liveRaids={
    [249]=true,  -- Onyxia's Lair
    [2981]=true, -- Hyjal Summit
    [3052]=true, -- The Barrow Deeps
}
function A.PlacesForMap(map)
    local result={}
    local hbd=LibStub('HereBeDragons-2.0',true)
    local function add(instance,x,y,name,category,description,direct,kind)
        if direct and direct~=map then
            -- The new raid doors only have zone percentages. Project them
            -- onto overviews without leaking pins into overlapping zones.
            if category~='raid' or not hbd or not hbd.GetWorldCoordinatesFromZone
                or not A.IsOverviewMap(map) then return end
            local east,north,world=hbd:GetWorldCoordinatesFromZone(x,y,direct)
            if not world then return end
            x,y=hbd:GetZoneCoordinatesFromWorldInstance(east,north,world,map)
        -- OpenMap stores game world north/east; HBD expects horizontal/vertical.
        elseif not direct then
            if not hbd then return end
            x,y=hbd:GetZoneCoordinatesFromWorldInstance(y,x,instance,map)
        end
        local p={map=map,x=x,y=y,name=name,category=category,description=description,kind=kind}
        if A.ValidPin(p) then result[#result+1]=p;return p end
    end
    local function entrance(v,entries,category)
        if #entries==0 then return end
        local names,rows={},{}
        local title=entries[1][2]:match('^(.-) %- ')
        for i,d in ipairs(entries) do
            local detail=d[4] and d[5] and (d[4]..'–'..d[5]) or (d[3] and 'Raid' or 'Dungeon')
            names[i]=d[2]..' ('..detail..')'
            if #entries>1 then
                if title and d[2]:match('^(.-) %- ')~=title then title=nil end
                rows[i]={name=d[2],detail=detail}
            end
        end
        -- Navigation and saved destinations keep the complete entrance label.
        local pin=add(v[1],v[2],v[3],table.concat(names,', '),category,nil,v.map)
        if pin and #rows>1 then
            if title then
                for _,row in ipairs(rows) do row.name=row.name:sub(#title+4) end
            end
            pin.entranceTitle=title or (category=='raid' and 'Raids' or 'Dungeons')
            pin.entranceRows=rows
        end
        return pin
    end
    for _,v in ipairs(A.MapPlaces.instances) do
        local dungeons,raids={},{}
        for _,d in ipairs(v[4]) do
            if not d[3] or liveRaids[d[1]] then
                local entries=d[3] and raids or dungeons
                entries[#entries+1]=d
            end
        end
        local dungeon=entrance(v,dungeons,'dungeon')
        local raid=entrance(v,raids,'raid')
        if dungeon and raid then dungeon.sharedEntrance=true;raid.sharedEntrance=true end
    end
    for _,v in ipairs(A.MapPlaces.transports) do
        if not ((v[1]=='boat' or v[1]=='zeppelin' or v[1]=='airship') and A.TransportData and A.TransportData.version==1) then
            add(v[3],v[4],v[5],v[2],'transport',v[1]..' route: '..v[2],nil,v[1])
        end
    end
    for _,row in ipairs(A.TransportData and A.TransportData.version==1 and A.TransportData.edges or {}) do
        if (row.kind=='boat' or row.kind=='zeppelin' or row.kind=='airship') and row.board then
            local method=({boat='Boat',zeppelin='Zeppelin',airship='Airship'})[row.kind]
            local p=add(row.board.instance,row.board.worldY,row.board.worldX,method..' to '..(row.toName or 'destination'),'transport',row.name,nil,row.kind)
            if p then p.transportID=row.id end
        end
    end
    local side=UnitFactionGroup('player')
    local faction=side=='Alliance' and 1 or side=='Horde' and 2
    local _,class
    if UnitClass then _,class=UnitClass('player') end
    for nodeID,v in pairs(A.MapFlights.nodes) do
        -- Mask 3 serves both factions. Nighthaven also requires a druid.
        if (v[5]==3 or v[5]==faction) and (not v[6] or v[6]==class) then
            local p=add(v[2],v[3],v[4],v[1],'flight')
            if p then p.flightNodeID=nodeID end
        end
    end
    return result
end
