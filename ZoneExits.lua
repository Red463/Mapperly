local _,A=...
local Z={};A.ZoneExits=Z
local cache,dataSeen={}

local function distance2(m,a,b)
    local dx,dy=(a.x-b.x)*m.width,(a.y-b.y)*m.height
    return dx*dx+dy*dy
end
-- Match an estimated road crossing only to a uniquely identifiable floor
-- crossing of the same border. Both approaches must agree in world yards.
-- Never merge separate structures or chain neighboring terrain samples.
function Z.Groups(map)
    local data=A.CrossingData
    if not data or data.version~=1 or not data.maps[map] then return {} end
    if dataSeen~=data then cache={};dataSeen=data end
    if cache[map] then return cache[map] end
    local rows={}
    for _,edge in ipairs(data.edges) do
        local here,there=edge.a,edge.b
        if there.mapID==map then here,there=there,here end
        if here.mapID==map and there.mapID~=map and data.maps[there.mapID] then
            rows[#rows+1]={edge=edge,here=here,there=there}
        end
    end
    local groups={}
    for _,road in ipairs(rows) do
        if road.edge.source=='road-boundary' then
            local match
            for _,floor in ipairs(rows) do
                if floor.edge.structure and floor.there.mapID==road.there.mapID
                    and distance2(data.maps[map],road.here,floor.here)<=65^2
                    and distance2(data.maps[road.there.mapID],road.there,floor.there)<=65^2 then
                    if match then match=nil;break end
                    match=floor
                end
            end
            if match then
                match.alternatives=match.alternatives or {}
                table.insert(match.alternatives,road);road.represented=true
            end
        end
    end
    for _,r in ipairs(rows) do
        if not r.represented then
            r.pin={map=map,x=r.here.x,y=r.here.y,target=r.there.mapID,category='border',
                name='Exit to '..data.maps[r.there.mapID].name,
                description='Walking connection in Mapperly’s route data. Click to view the destination map.'}
            if A.ValidPin(r.pin) then groups[#groups+1]=r end
        end
    end
    cache[map]=groups
    return groups
end

function Z.Append(map,pins)
    local groups=Z.Groups(map)
    local bounds=A.CrossingData and A.CrossingData.maps[map]
    local used,native={},{}
    for _,v in ipairs(C_Map.GetMapLinksForMap and C_Map.GetMapLinksForMap(map) or {}) do
        if v.position then
            local x,y=v.position:GetXY()
            local p={map=map,x=x,y=y,target=v.linkedUiMapID,category='border',name=v.name or 'Zone exit'}
            if A.ValidPin(p) then
                local nearest,best
                for _,g in ipairs(groups) do
                    if p.target==g.pin.target then
                        local d=distance2(bounds,p,g.here)
                        for _,alt in ipairs(g.alternatives or {}) do d=math.min(d,distance2(bounds,p,alt.here)) end
                        if d<=48^2 and (not best or d<best) then nearest,best=g,d end
                    end
                end
                local duplicate=nearest and used[nearest]
                if not nearest then
                    for _,n in ipairs(native) do
                        if p.target==n.target and (p.target or p.name==n.name) and
                            (bounds and distance2(bounds,p,n)<=8^2 or p.x==n.x and p.y==n.y) then duplicate=true;break end
                    end
                end
                if not duplicate then
                    pins[#pins+1]=p
                    if nearest then used[nearest]=true else native[#native+1]=p end
                end
            end
        end
    end
    for _,g in ipairs(groups) do if not used[g] then pins[#pins+1]=g.pin end end
end
