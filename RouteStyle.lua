local _,A=...
local S={};A.RouteStyle=S
local turquoise={38/255,220/255,193/255,1}
local ink={.025,.15,.18,.97}
local trail={.53,.73,.72,.44}
local fadedInk={.04,.14,.16,.32}
local shapes={dart=true,chevron=true,triangle=true,none=true}

function S.Color(key)
    local custom=A.db and A.db[key]
    if type(custom)=='table' then
        local valid=true
        for i=1,3 do
            local n=custom[i]
            if type(n)~='number' or not (n>=0 and n<=1) then valid=false;break end
        end
        if valid then return {custom[1],custom[2],custom[3],key=='routeCompletedColor' and trail[4] or 1} end
    end
    if key=='routeCompletedColor' then return trail end
    return turquoise
end

function S.Width()
    local width=A.db and A.db.routeLineWidth
    return type(width)=='number' and width>=1 and width<=6 and math.floor(width) or 5
end

function S.Shape()
    local shape=A.db and A.db.routeMarkerShape
    return shapes[shape] and shape or 'dart'
end

-- The route ends at the pointed tip. Keep the artwork above the actual
-- waypoint, including when the map canvas is zoomed.
S.pinOffset=7/16
function S.PinTexture(size)
    return 'Interface\\AddOns\\Mapperly\\Media\\Markers\\Route\\'..(size<=24 and 'Small\\' or '')..'Destination'
end
function S.ShowPin(view,anchor,x,y,size,unit)
    local pin=view.destination
    if not pin then
        pin=view.overlay:CreateTexture(nil,'OVERLAY',nil,5)
        view.destination=pin
    end
    if view.destinationSize~=size then
        pin:SetTexture(S.PinTexture(size))
        view.destinationSize=size
    end
    size=size*(unit or 1)
    pin:ClearAllPoints()
    pin:SetSize(size,size)
    pin:SetPoint('CENTER',view.overlay,anchor,x,y+size*S.pinOffset)
    pin:Show()
end

function S.Completed(plan,i)
    local current=A.RouteProgress.Segment(plan)
    return current~=nil and i<current
end
function S.Kind(plan,i)
    if plan.finalApproach or plan.finalPin and i==#plan.points then return 'approach' end
    if S.Completed(plan,i) then return 'completed' end
    if plan.points[i].transport or plan.points[i+1].transport then return 'transport' end
    return 'ahead'
end
function S.Key(plan)
    local J=A.Journey
    if not J or J.active~=plan then return tostring(plan)..':preview' end
    return tostring(plan)..':'..tostring(J and J.index)..':'..tostring(J and J.legIndex)..':'..tostring(J and J.structureIndex)..':'..tostring(J and J.crossing)
end
function S.Chevron(x,y,dx,dy,size)
    return x-dx*size-dy*size*.6,y-dy*size+dx*size*.6,x-dx*size+dy*size*.6,y-dy*size-dx*size*.6
end
function S.Hide(pool)
    if pool.darts then
        for _,dart in ipairs(pool.darts) do dart:Hide() end
    end
    for _,pair in ipairs(pool) do
        for _,line in ipairs(pair) do line:Hide() end
        for _,line in ipairs(pair.outline) do line:Hide() end
    end
end

local function showDart(pool,index,parent,options,x,y,dx,dy)
    pool.darts=pool.darts or {}
    local dart=pool.darts[index]
    if not dart then
        dart=parent:CreateTexture(nil,'OVERLAY',nil,3)
        dart:SetTexture('Interface\\AddOns\\Mapperly\\Media\\RouteDart')
        dart:SetSnapToPixelGrid(false);dart:SetTexelSnappingBias(0)
        pool.darts[index]=dart
    end
    local size=(options.minimap and 15 or 18)*(options.worldUnit or 1)
    dart:ClearAllPoints();dart:SetPoint('CENTER',parent,options.anchor,x,y)
    dart:SetSize(size,size);dart:SetRotation(math.atan2(-dx,dy))
    dart:Show()
end
function S.HideLines(pool)
    -- World-map lines are indexed by route point and may have gaps.
    for key,line in pairs(pool) do
        if key=='dots' then
            for _,dot in ipairs(line) do dot:Hide() end
        elseif key=='joins' then
            for _,join in ipairs(line) do join.edge:Hide();join.face:Hide() end
        else
            line:Hide()
            if line.routeCasing then line.routeCasing:Hide() end
        end
    end
end

local function showChevron(pool,index,parent,options,x,y,a,b,c,d)
    local thickness,anchor=options.thickness or 2,options.anchor
    local pair=pool[index]
    if not pair then
        pair={parent:CreateLine(nil,'OVERLAY'),parent:CreateLine(nil,'OVERLAY')}
        pair.outline={parent:CreateLine(nil,'OVERLAY'),parent:CreateLine(nil,'OVERLAY')}
        pool[index]=pair
        for k,face in ipairs(pair) do
            face:SetDrawLayer('OVERLAY',3);face:SetColorTexture(1,.96,.81,1)
            pair.outline[k]:SetDrawLayer('OVERLAY',2);pair.outline[k]:SetColorTexture(.03,.09,.10,.98)
        end
    end
    local triangle=options.shape=='triangle'
    if triangle and not pair[3] then
        pair[3]=parent:CreateLine(nil,'OVERLAY');pair[3]:SetDrawLayer('OVERLAY',3);pair[3]:SetColorTexture(1,.96,.81,1)
        pair.outline[3]=parent:CreateLine(nil,'OVERLAY');pair.outline[3]:SetDrawLayer('OVERLAY',2);pair.outline[3]:SetColorTexture(.03,.09,.10,.98)
    end
    for k=1,triangle and 3 or 2 do
        local face=pair[k]
        local edge=pair.outline[k]
        local ex,ey=k==1 and a or c,k==1 and b or d
        edge:SetThickness(thickness+1.5*(options.worldUnit or 1));face:SetThickness(thickness)
        local sx,sy=k==3 and a or x,k==3 and b or y
        edge:SetStartPoint(anchor,parent,sx,sy);face:SetStartPoint(anchor,parent,sx,sy)
        edge:SetEndPoint(anchor,parent,ex,ey);face:SetEndPoint(anchor,parent,ex,ey)
        edge:Show();face:Show()
    end
end

function S.Mark(pool,parent,ax,ay,bx,by,carry,used,options,consider)
    local dx,dy=bx-ax,by-ay;local length=math.sqrt(dx*dx+dy*dy)
    local gaps={}
    if length<.01 then return carry,used,gaps end
    dx,dy=dx/length,dy/length
    local distance=options.spacing-carry
    while distance<=length and used<options.limit do
        local x,y=ax+dx*distance,ay+dy*distance
        local a,b,c,d=S.Chevron(x,y,dx,dy,options.size)
        if not options.inside or options.inside(x,y) and options.inside(a,b) and options.inside(c,d) then
            if consider then
                consider(distance,x,y,a,b,c,d)
            else
                used=used+1
                showChevron(pool,used,parent,options,x,y,a,b,c,d)
                if not options.worldUnit then gaps[#gaps+1]={distance-options.size-2,distance+2} end
            end
        end
        distance=distance+options.spacing
    end
    return (carry+length)%options.spacing,used,gaps
end
function S.Pieces(ax,ay,bx,by,gaps)
    local dx,dy=bx-ax,by-ay;local length=math.sqrt(dx*dx+dy*dy)
    if length<.01 then return {} end
    local pieces={};local cursor=0
    local function append(first,last)
        if last-first>.01 then pieces[#pieces+1]={ax+dx*first/length,ay+dy*first/length,ax+dx*last/length,ay+dy*last/length} end
    end
    for _,gap in ipairs(gaps or {}) do append(cursor,math.max(cursor,math.min(length,gap[1])));cursor=math.max(cursor,math.min(length,gap[2])) end
    append(cursor,length);return pieces
end
local function reserveGap(segments,i,first,last)
    local s=segments[i]
    s.gaps[#s.gaps+1]={math.max(0,first),math.min(s.length,last)}
    -- Keep space around the glyph across dense route vertices, but never
    -- continue a gap across a teleport, clipped break or change of style.
    local j=i
    while first<0 and segments[j].connected do
        j=j-1;local p=segments[j]
        first=first+p.length;p.gaps[#p.gaps+1]={math.max(0,first),p.length}
    end
    last=last-s.length;j=i+1
    while last>0 and segments[j] and segments[j].connected do
        local p=segments[j];p.gaps[#p.gaps+1]={0,math.min(last,p.length)}
        last=last-p.length;j=j+1
    end
end

-- Place gold pointers by screen distance along each visible walk. The line
-- stays solid underneath, even when a bend spans several short segments.
local function markDarts(segments,markers,parent,options)
    local unit=options.worldUnit or 1
    local spacing=options.dartSpacing or options.spacing
    local nextAt,used,fromPlayer=spacing,0,false
    local best,bestDistance
    local last=segments[#segments]
    local placed={}
    local function visible(x,y)
        local r=(options.minimap and 8 or 10)*unit
        -- Keep the pin and its tip clear, including approaches from above.
        if last and not options.noEndCap and (last[3]-x)^2+(last[4]+9*unit-y)^2<(20*unit)^2 then return false end
        for i=1,#placed,2 do
            if (placed[i]-x)^2+(placed[i+1]-y)^2<(24*unit)^2 then return false end
        end
        local inside=options.inside
        return not inside or inside(x-r,y-r) and inside(x+r,y-r) and inside(x-r,y+r) and inside(x+r,y+r)
    end
    for _,s in ipairs(segments) do
        if not s.connected then nextAt=spacing;fromPlayer=false end
        if s.fromPlayer then fromPlayer=true end
        if s.kind=='ahead' and s.length>0 then
            local dx,dy=(s[3]-s[1])/s.length,(s[4]-s[2])/s.length
            while nextAt<=s.length do
                local x,y=s[1]+dx*nextAt,s[2]+dy*nextAt
                if visible(x,y) then
                    if options.minimap then
                        if fromPlayer then return showDart(markers,1,parent,options,x,y,dx,dy) end
                        local d=x*x+y*y
                        if not bestDistance or d<bestDistance then bestDistance=d;best={x,y,dx,dy} end
                    else
                        used=used+1
                        placed[2*used-1],placed[2*used]=x,y
                        showDart(markers,used,parent,options,x,y,dx,dy)
                        if used>=options.limit then return end
                    end
                end
                nextAt=nextAt+spacing
            end
            nextAt=nextAt-s.length
        end
    end
    if best then showDart(markers,1,parent,options,unpack(best)) end
end

local function markRoute(segments,markers,parent,options)
    local carry,used=0,0
    local best,index,position,glyph,fromPlayer,foundForward
    local function consider(distance,x,y,a,b,c,d)
        local radius2=x*x+y*y
        -- On switchbacks, a later returning leg may pass closer to the player.
        -- Prefer the first cue along their current, unbroken walking stretch.
        if not foundForward and (fromPlayer or not best or radius2<best) then
            best=radius2;position=distance;glyph={x,y,a,b,c,d,index}
            foundForward=fromPlayer
        end
    end
    for i,s in ipairs(segments) do
        if not s.connected then carry=0;fromPlayer=false end
        if s.fromPlayer then fromPlayer=true end
        if s.kind=='ahead' then
            index=i
            local gaps
            carry,used,gaps=S.Mark(markers,parent,s[1],s[2],s[3],s[4],carry,used,options,options.minimap and consider)
            for _,g in ipairs(gaps) do reserveGap(segments,i,g[1],g[2]) end
            if foundForward or used>=options.limit then break end
        end
    end
    if glyph then
        showChevron(markers,1,parent,options,unpack(glyph,1,6))
        reserveGap(segments,glyph[7],position-options.size-2,position+2)
    end
end

local function subpixel(region)
    if region.SetSnapToPixelGrid then region:SetSnapToPixelGrid(false) end
    if region.SetTexelSnappingBias then region:SetTexelSnappingBias(0) end
end

local function paintStroke(line,parent,anchor,ax,ay,bx,by,color,edgeColor,width,border)
    local edge=line.routeCasing
    if not edge then
        edge=parent:CreateLine(nil,'OVERLAY');line.routeCasing=edge
        edge:SetDrawLayer('OVERLAY',-1);line:SetDrawLayer('OVERLAY',0)
        subpixel(line);subpixel(edge)
    end
    edge:SetThickness(width+border);edge:SetColorTexture(unpack(edgeColor))
    line:SetThickness(width);line:SetColorTexture(unpack(color))
    edge:SetStartPoint(anchor,parent,ax,ay);line:SetStartPoint(anchor,parent,ax,ay)
    edge:SetEndPoint(anchor,parent,bx,by);line:SetEndPoint(anchor,parent,bx,by)
    edge:Show();line:Show()
end

local function stroke(base,pool,parent,ax,ay,bx,by,gaps,used,anchor,color,edgeColor,width,unit)
    local pieces=S.Pieces(ax,ay,bx,by,gaps)
    base:Hide()
    if base.routeCasing then base.routeCasing:Hide() end
    for i,piece in ipairs(pieces) do
        local line=base
        if i>1 then used=used+1;line=pool[used];if not line then line=parent:CreateLine(nil,'OVERLAY');pool[used]=line end end
        paintStroke(line,parent,anchor,piece[1],piece[2],piece[3],piece[4],color,edgeColor,width,1.5*(unit or 1))
    end
    return used
end

-- Native lines have flat ends. A matching round join fills the open wedge
-- on the outside of a bend. Both fills draw above every piece of casing.
local function joinAt(pool,index,parent,anchor,x,y,color,edgeColor,width,border)
    local join=pool[index]
    if not join then
        join={edge=parent:CreateTexture(nil,'OVERLAY',nil,-1),face=parent:CreateTexture(nil,'OVERLAY',nil,0)}
        for _,tex in pairs(join) do
            tex:SetTexture('Interface\\AddOns\\Mapperly\\Media\\RouteJoin')
            subpixel(tex)
        end
        pool[index]=join
    end
    local edge,face=join.edge,join.face
    edge:ClearAllPoints();face:ClearAllPoints()
    edge:SetPoint('CENTER',parent,anchor,x,y);face:SetPoint('CENTER',parent,anchor,x,y)
    edge:SetSize(width+border,width+border);face:SetSize(width,width)
    edge:SetVertexColor(unpack(edgeColor));face:SetVertexColor(unpack(color))
    edge:Show();face:Show()
end

local function dotAt(pool,index,parent,anchor,x,y,size)
    local dot=pool[index]
    if not dot then
        dot=parent:CreateTexture(nil,'OVERLAY',nil,1)
        dot:SetTexture('Interface\\AddOns\\Mapperly\\Media\\RouteDot')
        pool[index]=dot
    end
    dot:ClearAllPoints();dot:SetPoint('CENTER',parent,anchor,x,y)
    dot:SetSize(size,size);dot:Show()
end

function S.Render(segments,markers,fragments,parent,options)
    options.shape=S.Shape()
    local width=S.Width()
    local strokeWidth=width*(options.minimap and .7 or options.worldUnit or 1)
    local aheadColor=S.Color('routeAheadColor')
    local completedColor=S.Color('routeCompletedColor')
    local dotted,dashed=0,0
    for i,s in ipairs(segments) do
        local dx,dy=s[3]-s[1],s[4]-s[2]
        s.length=math.sqrt(dx*dx+dy*dy);s.gaps={}
        local p=segments[i-1]
        s.connected=p and not s.split and p.kind==s.kind and (p[3]-s[1])^2+(p[4]-s[2])^2<.0001
        if s.kind=='transport' then dotted=dotted+s.length
        elseif s.kind=='completed' then dashed=dashed+s.length end
    end
    if options.shape=='dart' then markDarts(segments,markers,parent,options)
    elseif options.shape~='none' then markRoute(segments,markers,parent,options) end
    -- A long visible route gets wider spacing instead of allocating thousands
    -- of decorative regions or cutting off the last half of a sailing leg.
    local mini,unit=options.minimap,options.worldUnit
    local dotPeriod=math.max(mini and 9 or 12*(unit or 1),dotted/(mini and 48 or 320))
    local dashPeriod=math.max(mini and 9 or 13,dashed/(mini and 48 or 360))
    local phase,usedDots,usedFragments,usedJoins=0,0,0,0
    fragments.dots=fragments.dots or {}
    fragments.joins=fragments.joins or {}
    for i,s in ipairs(segments) do
        if not s.connected then phase=0 end
        if s.kind=='transport' then
            s.base:Hide()
            if s.base.routeCasing then s.base.routeCasing:Hide() end
            -- Half-open segments let adjoining vertices share one regular
            -- pattern rather than stacking dots at each native sample.
            local at=(-phase)%dotPeriod
            while at<s.length-.0001 do
                local t=at/s.length
                local x,y=s[1]+(s[3]-s[1])*t,s[2]+(s[4]-s[2])*t
                if not options.inside or options.inside(x,y) then
                    usedDots=usedDots+1
                    dotAt(fragments.dots,usedDots,parent,options.anchor,x,y,(mini and 3.8 or 4.6*(unit or 1))*math.sqrt(width/5))
                end
                at=at+dotPeriod
            end
            phase=(phase+s.length)%dotPeriod
        elseif s.kind=='approach' then
            -- Fit whole dashes to the clipped segment so both ends stay visible.
            local count=math.min(64,math.max(1,math.floor(s.length/(mini and 10 or 13*unit)+.5)))
            local period=s.length/(count-.4)
            for i=1,count-1 do s.gaps[i]={(i-.4)*period,i*period} end
            usedFragments=stroke(s.base,fragments,parent,s[1],s[2],s[3],s[4],s.gaps,
                usedFragments,options.anchor,aheadColor,ink,strokeWidth,unit)
        elseif unit or s.kind=='ahead' and #s.gaps==0 then
            local completed=s.kind=='completed'
            local color,edgeColor=completed and completedColor or aheadColor,completed and fadedInk or ink
            local width,border=strokeWidth*(completed and .56 or 1),1.5*(unit or 1)
            paintStroke(s.base,parent,options.anchor,s[1],s[2],s[3],s[4],color,edgeColor,width,border)
            if s.connected and #segments[i-1].gaps==0 then
                usedJoins=usedJoins+1
                joinAt(fragments.joins,usedJoins,parent,options.anchor,s[1],s[2],color,edgeColor,width,border)
            end
            if i==#segments and s.kind=='ahead' and not options.noEndCap then
                usedJoins=usedJoins+1
                joinAt(fragments.joins,usedJoins,parent,options.anchor,s[3],s[4],color,edgeColor,width,border)
            end
        else
            local completed=s.kind=='completed'
            if completed then
                local at=dashPeriod*.57-phase
                while at<s.length do
                    s.gaps[#s.gaps+1]={at,at+dashPeriod*.43};at=at+dashPeriod
                end
                phase=(phase+s.length)%dashPeriod
            elseif #s.gaps>1 then
                table.sort(s.gaps,function(a,b) return a[1]<b[1] end)
            end
            usedFragments=stroke(s.base,fragments,parent,s[1],s[2],s[3],s[4],s.gaps,
                usedFragments,options.anchor,completed and completedColor or aheadColor,
                completed and fadedInk or ink,strokeWidth*(completed and .56 or 1))
        end
    end
end
