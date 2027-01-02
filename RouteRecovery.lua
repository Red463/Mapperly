local _,A=...
local R={};A.RouteRecovery=R
local state={}
function R.Clear() state={} end
function R.LegChanged()
    state.join=nil;state.offSince=nil;state.lastCheck=nil;state.probe=nil;state.live=nil
end
function R.IsOffRoute() return state.offSince~=nil end
function R.Connector(plan)
    local J=A.Journey
    if state.live and state.plan==plan and J.active==plan and state.probe.index==J.index
        and not J.paused and not J.crossing and not J.inStructure then return state.live end
end
local function valid(n) return not (issecretvalue and issecretvalue(n)) and type(n)=='number' and n==n and math.abs(n)<math.huge end
local function clock()
    local ok,n=pcall(function() return GetTime() end)
    if ok and valid(n) then return n end
end
local function project(p,a,b,z)
    local dx,dy=(b.x-a.x)*z.widthYards,(b.y-a.y)*z.heightYards
    local px,py=(p.x-a.x)*z.widthYards,(p.y-a.y)*z.heightYards
    local length=dx*dx+dy*dy
    local t=length>0 and math.max(0,math.min(1,(px*dx+py*dy)/length)) or 0
    return math.sqrt((px-t*dx)^2+(py-t*dy)^2),t
end
local function along(a,b,t)
    return {mapID=a.mapID,x=a.x+(b.x-a.x)*t,y=a.y+(b.y-a.y)*t}
end
local function yards(a,b,z)
    return math.sqrt(((b.x-a.x)*z.widthYards)^2+((b.y-a.y)*z.heightYards)^2)
end
local function deviation(now,canReplan)
    state.offSince=state.offSince or now
    if canReplan~=false and now-state.offSince>=3 and (not state.lastAttempt or now-state.lastAttempt>=10) then
        state.lastAttempt=now;return {replan=true}
    end
    return {}
end
-- A detour can expose the street past a missed turn. Only inspect a short
-- forward span of this walk, stopping at reversals, breaks and handoffs.
local function steer(p,z,index,last,t,segment)
    local points=state.plan.points
    local a,b=points[index-1],points[index]
    local probe=state.probe
    local live=state.live
    if live and probe.index==index and live.z==p.z and live.x==p.x and live.y==p.y then
        return index
    end
    local aim=index
    if not probe or probe.index~=index or yards(probe,p,z)>=1 or math.abs((probe.z or 0)-(p.z or 0))>=1 then
        local span=(1-t)*yards(a,b,z)
        local limit=index
        local dx,dy=(b.x-a.x)*z.widthYards,(b.y-a.y)*z.heightYards
        for i=index+1,math.min(last,index+4) do
            local prev,q=points[i-1],points[i]
            if q.mapID~=p.mapID or q.breakBefore or q.transport then break end
            span=span+yards(prev,q,z)
            if span>72 or dx*(q.x-prev.x)*z.widthYards+dy*(q.y-prev.y)*z.heightYards<0 then break end
            limit=i
        end
        for i=limit,index+1,-1 do
            if yards(p,points[i],z)<=72 and project(p,points[i-1],points[i],z)<=48 and segment(p,points[i]) then
                aim=i;break
            end
        end
        state.probe={index=aim,x=p.x,y=p.y,z=p.z}
    end
    if aim==index and not segment(p,b) then state.live=nil;return end
    state.live={mapID=p.mapID,x=p.x,y=p.y,z=p.z}
    return aim
end
function R.Update(p,now,canReplan)
    local J=A.Journey;local plan=J and J.active
    if J and J.ReleaseAccessStructure then J.ReleaseAccessStructure(p) end
    if A.Flights and A.Flights.OnTaxi()==true then R.LegChanged();return {} end
    if J and J.Leg() and (J.Leg().kind=='transport' or (J.Leg().portalGuidance or J.Leg().cityGuidance) and not J.inStructure) then R.LegChanged();return {} end
    if not plan or J.paused or type(p)~='table' or p.mapID~=J.MapID() or not valid(p.x) or not valid(p.y) or not A.ValidPin({map=p.mapID,x=p.x,y=p.y,name='Route position'}) then
        R.LegChanged();return {}
    end
    now=now or clock();if not valid(now) then return {} end
    if J.inStructure and A.Structures and A.Structures.Contains(p,J.inStructure) then R.LegChanged();return {} end
    if state.plan~=plan or state.time and now<state.time then
        state={plan=plan,lastAttempt=state.time and now>=state.time and state.lastAttempt or nil}
    end
    state.time=now
    local due=not state.lastCheck or now-state.lastCheck>=.5
    if J.inStructure then
        -- Native corridors have world coordinates. Recovery is only possible
        -- after leaving the corridor onto permitted outdoor terrain.
        state.live=nil;state.probe=nil;state.join=nil
        if not due then return {} end
        state.lastCheck=now
        if not A.Terrain.Segment(p,p) then state.offSince=nil;return {} end
        return deviation(now,canReplan)
    end
    local z=A.Terrain.Zone(J.MapID());local index=J.index
    local first,last=J.Bounds()
    if not z or not index or not plan.points[index] or #plan.points>2049 then return {} end
    local a=J.crossing and plan.points[index] or plan.points[math.max(first,index-1)]
    local b=J.crossing and J.Current() or plan.points[index]
    local current,t=project(p,a,b,z)
    local walk=not J.crossing and index>first and plan.kind~='direct'
        and not b.breakBefore and not a.transport and not b.transport and a.mapID==p.mapID and b.mapID==p.mapID
    -- Journey turns the arrow up to eight yards early. Walking the last
    -- stretch into that corner is normal progress, not a new shortcut.
    local turning=walk and current>=3 and current<=8 and index>first+1 and project(p,plan.points[index-2],a,z)<3
    local detour=walk and not turning and current>=3 and current<=48
    if not detour then
        state.live=nil;state.probe=nil
        if not due then return {} end
    end
    local segment=A.Terrain.Segment
    local mesh=J.OnMesh and J.OnMesh()
    if mesh then
        -- The outdoor mask may be blocked under a perfectly usable street.
        -- Rejoin only from the current floor, including at overlapping turns.
        local nearZ=A.CityMesh.FloorHint(plan,J.index,p)
        segment=function(a,b) return A.CityMesh.Segment(a,b,nearZ) end
    end
    if detour then
        local aim=steer(p,z,index,last,t,segment)
        if aim then
            J.index=aim;state.join=nil;state.offSince=nil
            return {onRoute=true}
        end
        if not due then return {} end
    end
    state.lastCheck=now
    if not segment(p,p) then state.join=nil;state.offSince=nil;return {} end
    local nearest=along(a,b,t)
    if walk and current<3 and segment(p,b) and segment(p,nearest) then
        state.join=nil;state.offSince=nil;return {onRoute=true}
    end
    local minimum=current;local best;local nearby={}
    for i=index+1,last do
        local d,f=project(p,plan.points[i-1],plan.points[i],z)
        local q
        if d<minimum or d<=12 then q=along(plan.points[i-1],plan.points[i],f) end
        if d<minimum then minimum=d;nearest=q end
        if d<=12 then
            local candidate={index=i,d=d,point=q};nearby[#nearby+1]=candidate
            if not best or d<best.d then best=candidate end
        end
    end
    local ambiguous=false
    if best then
        local first,last=best.index,best.index
        for _,candidate in ipairs(nearby) do if candidate.d<=best.d+4 then first=math.min(first,candidate.index);last=math.max(last,candidate.index) end end
        ambiguous=last-first>1
        if last-first==1 then
            -- Adjacency is only unambiguous near the common vertex. Farther
            -- away, a hairpin can put two different legs alongside each other.
            local shared=plan.points[first]
            ambiguous=project(p,shared,shared,z)>12
        end
    end
    if current>18 and best and not ambiguous and segment(p,best.point) and segment(p,plan.points[best.index]) then
        if not state.join or best.index<state.join.index or best.index>state.join.index+1 then
            state.join={index=best.index,since=now}
        else state.join.index=best.index end
        if now-state.join.since>=2 then
            J.index=best.index;state.join=nil;state.offSince=nil
            return {rejoined=true}
        end
    else state.join=nil end
    local off=minimum>30 or not segment(p,nearest) or (mesh or detour) and not segment(p,plan.points[index])
    if not off then
        state.offSince=nil
        return {onRoute=current<=12 and segment(p,plan.points[index])}
    end
    return deviation(now,canReplan)
end
