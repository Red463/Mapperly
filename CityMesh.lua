-- Convex walking surfaces in map yards. Neighbours share a real 3D edge.
-- A street and a room above it can overlap without becoming neighbours.
local _,A=...
local M={}
A.CityMesh=M
local abs,sqrt,min,max,floor=math.abs,math.sqrt,math.min,math.max,math.floor
local alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
local digits={}
for i=1,64 do digits[alphabet:byte(i)]=i-1 end
local function read(s,i)
    local a,b,c=s:byte(i,i+2)
    return digits[a]*4096+digits[b]*64+digits[c]
end
local function getMesh(map)
    return A.CityMeshData and A.CityMeshData[map] or A.WorldMesh and A.WorldMesh.Get(map)
end
local function position(s,i,mesh,id)
    if mesh.world then return A.WorldMesh.Position(s,i,mesh,id) end
    local a,b=s:byte(i+6,i+7)
    return read(s,i)/20,read(s,i+3)/20,(digits[a]*64+digits[b])/20
end
local function neighbor(mesh,s,i,id)
    if mesh.world then return A.WorldMesh.Neighbor(s,i+6,id) end
    return read(s,i+8)
end
local function finite(v)
    return not (issecretvalue and issecretvalue(v)) and type(v)=='number' and v==v and abs(v)<math.huge
end
local function cross(a,b,c)
    return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
end
local function distance(a,b)
    return sqrt((a.x-b.x)^2+(a.y-b.y)^2+(a.z-b.z)^2)
end
local function mix(a,b,t)
    return {x=a.x+(b.x-a.x)*t,y=a.y+(b.y-a.y)*t,z=a.z+(b.z-a.z)*t}
end

-- Search works on the packed graph. Only endpoint, steering and corridor
-- polygons need vertices. Keep a bounded working set across arrow ticks.
local cachedMesh,cache,slot,order=nil,{},0,{}
local function polygon(mesh,id)
    if cachedMesh~=mesh then cachedMesh,cache,slot,order=mesh,{},0,{} end
    if cache[id] then return cache[id] end
    local s=mesh.polys[id]
    if not s then return end
    local poly={}
    for i=9,#s,mesh.world and 9 or 11 do
        local x,y,z=position(s,i,mesh,id)
        poly[#poly+1]={x=x,y=y,z=z,neighbor=neighbor(mesh,s,i,id)}
    end
    poly[0]=poly[#poly]
    slot=slot%512+1
    if order[slot] then cache[order[slot]]=nil end
    cache[id],order[slot]=poly,id
    return poly
end

-- Interpolate the floor over a triangle fan. The packed mesh has clockwise
-- winding. Outside points project to the closest edge within the tolerance.
local function project(poly,p)
    if not poly then return end
    local best,d2
    for i=1,#poly do
        local a,b=poly[i-1],poly[i]
        if cross(a,b,p)>1e-7 then
            local x,y=b.x-a.x,b.y-a.y
            local q=mix(a,b,max(0,min(1,((p.x-a.x)*x+(p.y-a.y)*y)/(x*x+y*y))))
            local d=(q.x-p.x)^2+(q.y-p.y)^2
            if not d2 or d<d2 then best,d2=q,d end
        end
    end
    if best then return best,d2 end
    local a=poly[1]
    for i=3,#poly do
        local b,c=poly[i-1],poly[i]
        local area=cross(a,b,c)
        if area< -1e-9 then
            local u,v=cross(a,p,c)/area,cross(a,b,p)/area
            if u>=-1e-6 and v>=-1e-6 and u+v<=1.000001 then
                return {x=p.x,y=p.y,z=a.z+(b.z-a.z)*u+(c.z-a.z)*v},0
            end
        end
    end
end

local function locate(mesh,p,nearZ,radius,region)
    local pos={x=p.x*mesh.width,y=p.y*mesh.height}
    local ids=mesh.world and A.WorldMesh.Near(mesh,pos,radius or 1.5) or mesh.cells[floor(pos.y/16)*128+floor(pos.x/16)]
    if not ids then return end
    local z=finite(p.z) and p.z~=0 and p.z or nil
    local best,score
    for i=1,#ids,mesh.world and 1 or 3 do
        local id=mesh.world and ids[i] or read(ids,i)
        local q,d=project(polygon(mesh,id),pos)
        if q and d<=(radius or 1.5)^2 and (not z or abs(z-q.z)<=2.5) then
            local delta=(z or nearZ) and abs(q.z-(z or nearZ)) or 0
            local cost=d+delta*delta*.1
            if mesh.world and not z and not nearZ and not region then cost=cost+A.WorldMesh.FloorPenalty(mesh,id) end
            if (not score or cost<score or cost==score and q.z<best.z)
                and (not region or A.WorldMesh.Region(mesh,id)==region) then
                best,score=q,cost
                q.poly,q.offset=id,sqrt(d)
                if d==0 then q.original=p end
            end
        end
    end
    return best
end

-- Trace the line through successive shared edges. A missing neighbour is
-- a wall, even if the terrain below the building is perfectly flat.
local function clear(mesh,a,b)
    local id,at=a.poly,0
    for step=1,256 do
        local poly=polygon(mesh,id)
        if not poly then return false end
        local exit,nextID=2,nil
        for i=1,#poly do
            local v,w=poly[i-1],poly[i]
            local endSide=cross(v,w,b)
            if endSide>1e-6 then
                local startSide=cross(v,w,a)
                if endSide>startSide then
                    local t=startSide/(startSide-endSide)
                    if t>=at-1e-7 and t<exit then
                        -- A tile side may be split into several collinear
                        -- portals. Cross only the piece containing the hit.
                        local x,y=a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t
                        if (x-v.x)*(x-w.x)+(y-v.y)*(y-w.y)<=1e-6 then
                            exit,nextID=t,v.neighbor
                        end
                    end
                end
            end
        end
        if not nextID then
            local q,d=project(poly,b)
            return q and d<1e-8 and abs(q.z-b.z)<(mesh.world and 1.01 or .5) or false
        end
        if nextID==0 then return false end
        id,at=nextID,exit
    end
    return false
end

local function surface(mesh,p,nearZ)
    if p.poly and mesh.polys[p.poly] and finite(p.z) then
        local q={x=p.x*mesh.width,y=p.y*mesh.height,z=p.z,poly=p.poly}
        local floorPoint,d=project(polygon(mesh,p.poly),q)
        if floorPoint and d<1e-8 and abs(floorPoint.z-p.z)<(mesh.world and 1.01 or .5) then return q end
        return
    end
    return locate(mesh,p,nearZ)
end
-- Forever can supply zero instead of altitude. Estimate the current level
-- along the active segment, never from a later turn on an overlapping floor.
function M.FloorHint(plan,index,p)
    local mesh=getMesh(p.mapID)
    local a,b=plan.points[index-1],plan.points[index]
    if not a or not a.poly or a.mapID~=b.mapID then return b.z end
    local dx,dy=(b.x-a.x)*mesh.width,(b.y-a.y)*mesh.height
    local x,y=(p.x-a.x)*mesh.width,(p.y-a.y)*mesh.height
    local t=max(0,min(1,(dx*x+dy*y)/max(.000001,dx*dx+dy*dy)))
    return a.z+t*(b.z-a.z)
end
-- Steering and recovery trace several lines from the same player position.
-- Reuse just that floor lookup. Every destination still needs its own trace.
local origin={}
local function startSurface(mesh,a,nearZ)
    if a.poly then return surface(mesh,a,nearZ) end
    if origin.mesh==mesh and origin.x==a.x and origin.y==a.y and origin.z==a.z and origin.hint==nearZ then
        return origin.point
    end
    local s=locate(mesh,a,nearZ)
    if s then
        origin.mesh,origin.x,origin.y,origin.z,origin.hint,origin.point=mesh,a.x,a.y,a.z,nearZ,s
    end
    return s
end
function M.Segment(a,b,nearZ)
    local mesh=getMesh(a.mapID)
    if not mesh or b.mapID~=a.mapID then return false end
    local s=startSurface(mesh,a,nearZ)
    local t=s and (a==b and s or surface(mesh,b,s.z))
    return t and clear(mesh,s,t) or false
end

function M.Endpoints(a,b)
    if a.mapID~=b.mapID then return end
    local mesh=getMesh(a.mapID)
    if not mesh then return end
    local zone=A.Terrain.Zone(a.mapID)
    if not zone or abs(mesh.width-zone.widthYards)>.001 or abs(mesh.height-zone.heightYards)>.001 then return end
    local start=locate(mesh,a)
    -- Vendors can stand behind counters. Stop on the reachable side and
    -- report the separation instead of extending a line through furniture.
    local region=start and mesh.world and A.WorldMesh.Region(mesh,start.poly)
    local goal=start and locate(mesh,b,nil,4,region)
    if goal then return {mesh=mesh,start=start,goal=goal,mapID=a.mapID} end
end
function M.Supports(p,goal)
    local mesh=getMesh(p.mapID)
    return mesh and locate(mesh,p,nil,goal and 4 or 1.5)~=nil
end

-- Terrain crossings at the capital gates can end beside the street on
-- a separate surface. Require both map projections to agree on the road.
local gates={
    [1453]={1429,.73,.92,.74,.94},
    [1454]={1411,.49,.92,.49,.94},
}
function M.Gate(map)
    local g=gates[map]
    if not g or not A.WorldMesh or not A.WorldMesh.Get(g[1]) then return end
    local a,b={mapID=map,x=g[2],y=g[3]},{mapID=map,x=g[4],y=g[5]}
    local u,v=A.TravelNetwork.Transform(a,g[1]),A.TravelNetwork.Transform(b,g[1])
    if not u or not v then return end
    local city,outside=M.Endpoints(a,b),M.Endpoints(v,u)
    if city and outside and city.start.offset+city.goal.offset+outside.start.offset+outside.goal.offset==0
        and abs(city.start.z-outside.goal.z)<1 and abs(city.goal.z-outside.start.z)<1
        and M.Segment(a,b) and M.Segment(b,a) and M.Segment(u,v) and M.Segment(v,u) then
        a.z,v.z=city.start.z,outside.start.z
        return a,v
    end
end

-- Service and quest pickers normally move blocked pins to nearby terrain.
-- Preserve the real destination when a local mesh journey can reach it.
function M.CoversGoal(goal,start)
    if not getMesh(goal.mapID) then return false end
    start=start or A.Journey.PlayerPosition()
    if start and start.mapID~=goal.mapID then
        return M.Supports(goal,true)
    end
    return start and M.Endpoints(start,goal)~=nil or false
end

-- Index the frontier by polygon. A better score moves an existing polygon
-- up the heap without allocating another queue entry or keeping stale work.
local function frontier()
    local heap,priority,index={},{},{}
    local function put(i,id)
        heap[i],index[id]=id,i
    end
    local function push(id,score)
        local i=index[id] or #heap+1
        priority[id]=score
        while i>1 do
            local parent=floor(i/2)
            if priority[heap[parent]]<=score then break end
            put(i,heap[parent])
            i=parent
        end
        put(i,id)
    end
    local function pop()
        if #heap==0 then return end
        local first,last=heap[1],table.remove(heap)
        index[first]=nil
        if #heap>0 then
            local i=1
            while i*2<=#heap do
                local child=i*2
                if child<#heap and priority[heap[child+1]]<priority[heap[child]] then child=child+1 end
                if priority[heap[child]]>=priority[last] then break end
                put(i,heap[child])
                i=child
            end
            put(i,last)
        end
        return first
    end
    return push,pop
end

local function search(ctx,options)
    local mesh,start,goal=ctx.mesh,ctx.start.poly,ctx.goal.poly
    local terrain,job=A.Terrain,A.PlanningJob
    local roads=options.preferRoads and A.Roads and A.Roads.Zone(ctx.mapID,terrain.Zone(ctx.mapID))
    local penalty=roads and select(3,A.Roads.Strength(options.roadPreferenceStrength)) or 1
    local gx,gy,gz=position(mesh.polys[goal],1,mesh,goal)
    local push,pop=frontier()
    local previous,cost={}, {[start]=0}
    local count,limit=0,min(mesh.world and 60000 or #mesh.polys,options.maxWalkingCells or math.huge)
    local batch=job and job.IsAutomatic() and 16 or 32
    if job then job.BeginPath(ctx.mapID);job.Report('Finding a 3D walking route') end
    push(start,0)
    for id in pop do
        if id==goal or count>=limit then
            if job then job.PathProgress(count) end
            ctx.work=count
            if id==goal then return previous end
            return
        end
        count=count+1
        if count%batch==0 and terrain.Checkpoint then
            if job then job.PathProgress(count) end
            terrain.Checkpoint()
        end
        local row=mesh.polys[id]
        local x,y,z=position(row,1,mesh,id)
        for i=9,#row,mesh.world and 9 or 11 do
            local n=neighbor(mesh,row,i,id)
            if n~=0 then
                local dest=mesh.polys[n]
                if not dest then ctx.work=count;return end
                local u,v,h=position(dest,1,mesh,n)
                local step=sqrt((x-u)^2+(y-v)^2+(z-h)^2)
                if mesh.world and n~=goal and (u<0 or u>mesh.width or v<0 or v>mesh.height) then step=math.huge end
                if roads and not A.Roads.Cell(roads,floor(u/mesh.width*roads.w),floor(v/mesh.height*roads.h)) then
                    step=step*penalty
                end
                local g=cost[id]+step
                if g<math.huge and (not cost[n] or g<cost[n]) then
                    previous[n],cost[n]=id,g
                    push(n,g+sqrt((gx-u)^2+(gy-v)^2+(gz-h)^2))
                end
            end
        end
    end
    ctx.work=count
    if job then job.PathProgress(count) end
end

-- Tighten a funnel between the left and right ends of each shared edge.
-- Inset the corners slightly so runs through a vertex are unambiguous.
local function turns(ctx,previous)
    local gates={}
    local id=ctx.goal.poly
    while previous[id] do
        local poly=polygon(ctx.mesh,previous[id])
        if not poly then return end
        for i=1,#poly do
            local a,b=poly[i-1],poly[i]
            if a.neighbor==id then
                local t=min(.25,.15/distance(a,b))
                local l,r=mix(a,b,t),mix(a,b,1-t)
                l.poly,r.poly=id,id
                gates[#gates+1]={l,r}
                break
            end
        end
        id=previous[id]
        if #gates%32==0 and A.Terrain.Checkpoint then A.Terrain.Checkpoint() end
    end
    gates[0]={ctx.goal,ctx.goal}
    local result={ctx.start}
    local apex,left,right=ctx.start,ctx.start,ctx.start
    local i,li,ri=#gates
    while i>=0 do
        local l,r=gates[i][1],gates[i][2]
        local corner,at
        if cross(apex,right,r)>=0 then
            if right==apex or cross(apex,left,r)<=0 then right,ri=r,i
            else corner,at=left,li end
        end
        if not corner and cross(apex,left,l)<=0 then
            if left==apex or cross(apex,right,l)>=0 then left,li=l,i
            else corner,at=right,ri end
        end
        if corner then
            result[#result+1]=corner
            apex,left,right=corner,corner,corner
            i=at
        end
        i=i-1
    end
    result[#result+1]=ctx.goal
    return result
end

function M.Path(ctx,options)
    local previous=search(ctx,options)
    if not previous then return nil,'Route search reached its limit. Try a closer waypoint.' end
    local path=turns(ctx,previous)
    if not path then return nil,'Walking geometry unavailable.' end
    local points,length={},0
    for i,q in ipairs(path) do
        if i>1 then
            if not clear(ctx.mesh,path[i-1],q) then return nil,'Walking clearance could not be confirmed.' end
            length=length+distance(path[i-1],q)
        end
        points[i]={mapID=ctx.mapID,x=q.original and q.original.x or q.x/ctx.mesh.width,
            y=q.original and q.original.y or q.y/ctx.mesh.height,z=q.z,poly=q.poly}
        if points[i].x<0 or points[i].x>1 or points[i].y<0 or points[i].y>1 then return nil,'Route leaves this map.' end
        if i%8==0 and A.Terrain.Checkpoint then A.Terrain.Checkpoint() end
    end
    points[1].meshOffset=ctx.goal.offset
    return points,length
end
