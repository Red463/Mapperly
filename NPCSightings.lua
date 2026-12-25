local _, A = ...
local N = {revision=0}
A.NPCSightings = N

-- Read the unit the game is interacting with. A selected target can be a
-- different NPC, especially during right-click or mouseover interactions.
local events = {
    GOSSIP_SHOW=true, TAXIMAP_OPENED=true, CONFIRM_BINDER=true,
    PLAYER_INTERACTION_MANAGER_FRAME_SHOW=true, MERCHANT_SHOW=true,
    TRAINER_SHOW=true, QUEST_GREETING=true, QUEST_DETAIL=true,
    QUEST_PROGRESS=true, QUEST_COMPLETE=true, BANKFRAME_OPENED=true,
    AUCTION_HOUSE_SHOW=true, PET_STABLE_SHOW=true,
}
function N.Register(frame)
    for event in pairs(events) do
        if event~='GOSSIP_SHOW' and event~='TAXIMAP_OPENED' and event~='CONFIRM_BINDER' then
            -- Some client builds expose a service only via the interaction manager.
            pcall(frame.RegisterEvent,frame,event)
        end
    end
end

local function public(v) return not issecretvalue or not issecretvalue(v) end
local function number(v)
    return public(v) and type(v)=='number' and v==v and math.abs(v)<1000000
end
local function read(fn,...)
    if type(fn)~='function' then return end
    local ok,v=pcall(fn,...)
    if ok and public(v) then return v end
end
local function faction()
    local side=read(UnitFactionGroup,'player')
    if side=='Alliance' then return 'A' elseif side=='Horde' then return 'H' end
end
local function unitPosition(unit)
    if type(UnitPosition)~='function' then return end
    local ok,north,east,_,instance=pcall(UnitPosition,unit)
    if ok and number(east) and number(north) and number(instance) and instance>=0
        and (north~=0 or east~=0) then return east,north,instance end
end
local function distance2(x,y,p)
    return (p.worldX-x)^2+(p.worldY-y)^2
end
local function position(map,unit)
    local b=A.CrossingData and A.CrossingData.maps[map]
    if not b then return end
    local px,py,instance=unitPosition('player')
    if instance and instance~=b.instance then return end
    if not px then
        local v=read(C_Map.GetPlayerMapPosition,map,'player')
        if not v then return end
        local ok,x,y=pcall(v.GetXY,v)
        if not ok or not number(x) or not number(y) or x<0 or x>1 or y<0 or y>1 or (x==0 and y==0) then return end
        px,py,instance=b.west-x*b.width,b.north-y*b.height,b.instance
    end
    -- UnitPosition is commonly unavailable for NPCs. The player's position
    -- beside the NPC is then a useful, explicitly approximate destination.
    local nx,ny,ni=unitPosition(unit)
    local exact=ni==instance and (nx-px)^2+(ny-py)^2<=20^2
    local wx,wy=exact and nx or px,exact and ny or py
    local x,y=(b.west-wx)/b.width,(b.north-wy)/b.height
    if x<0 or x>1 or y<0 or y>1 then return end
    return {mapID=map,x=x,y=y,worldX=wx,worldY=wy,instance=instance,exact=exact}
end

local function valid(p)
    return type(p)=='table' and number(p.worldX) and number(p.worldY) and number(p.instance)
        and number(p.mapID) and number(p.x) and number(p.y) and (p.side=='A' or p.side=='H')
        and type(p.name)=='string' and type(p.seen)=='number' and p.seen>=0 and p.seen<1e11
end
local count=0
local function evict(buckets)
    local id,index,oldest
    for key,list in pairs(buckets) do
        for i,p in ipairs(list) do
            if not oldest or p.seen<oldest then id,index,oldest=key,i,p.seen end
        end
    end
    if id then
        table.remove(buckets[id],index)
        if #buckets[id]==0 then buckets[id]=nil end
        count=count-1
    end
end
function N.Initialize(db)
    count=0
    local buckets={}
    if type(db.npcSightings)=='table' then
        for id,list in pairs(db.npcSightings) do
            if number(id) and id>0 and type(list)=='table' then
                for i=1,math.min(#list,8) do
                    if valid(list[i]) and count<4096 then
                        buckets[id]=buckets[id] or {}
                        table.insert(buckets[id],list[i])
                        count=count+1
                    end
                end
            end
        end
    end
    db.npcSightings=buckets
    N.revision=N.revision+1
end

function N.Capture(event)
    if not events[event] or not A.db.recordNPCs or not C_Map or read(InCombatLockdown) then return end
    local unit='npc'
    local guid=read(UnitGUID,unit)
    if not guid and event:find('^QUEST_') then
        unit='questnpc'
        guid=read(UnitGUID,unit)
    end
    local id=type(guid)=='string' and tonumber(guid:match('^Creature%-%d+%-%d+%-%d+%-%d+%-(%d+)%-'))
    if not number(id) or id<=0 then return end
    local side,map=faction(),read(C_Map.GetBestMapForUnit,'player')
    if not side or not number(map) then return end
    local p=position(map,unit)
    if not p then return end
    local name=read(UnitName,unit)
    p.name=type(name)=='string' and name:sub(1,120) or ('NPC '..id)
    p.seen=read(GetServerTime) or read(time) or 0
    p.side=side
    local buckets=A.db.npcSightings
    local list=buckets[id] or {}
    for i,old in ipairs(list) do
        if old.side==side and old.instance==p.instance and distance2(p.worldX,p.worldY,old)<=16^2 then
            if old.exact and not p.exact then old.seen=p.seen;return end
            if old.exact==p.exact and old.mapID==map and distance2(p.worldX,p.worldY,old)<1 then
                old.seen=p.seen;return
            end
            table.remove(list,i);count=count-1;break
        end
    end
    if #list>=8 then table.remove(list);count=count-1 end
    if count>=4096 then evict(buckets) end
    table.insert(list,1,p)
    buckets[id]=list
    count=count+1
    N.revision=N.revision+1
end

-- Only move the closest bundled spawn. The same creature ID can identify
-- several NPCs, sometimes in the same town. Never modify the source tables.
local anchors
local function closest(id,x,y,p)
    if not anchors then
        anchors={}
        local function add(key,wx,wy,i)
            if not key then return end
            local list=anchors[key] or {}
            for _,a in ipairs(list) do
                if a.instance==i and a.worldX==wx and a.worldY==wy then return end
            end
            list[#list+1]={worldX=wx,worldY=wy,instance=i}
            anchors[key]=list
        end
        for _,r in ipairs(A.BundledServices or {}) do
            if r.category=='inn' then add(r.id,r.y,r.x,r.instance) end
        end
        for i,rows in pairs(A.ServiceDirectory or {}) do
            for _,r in ipairs(rows) do add(r.id,r.y,r.x,i) end
        end
        local function addQuest(r) add(r.npcID,r.worldX,r.worldY,r.instance) end
        for _,q in pairs(A.QuestCatalogData and A.QuestCatalogData.quests or {}) do
            for _,r in ipairs(q.starters or {}) do addQuest(r) end
        end
        for _,rows in pairs(A.QuestLocationData and A.QuestLocationData.quests or {}) do
            for _,r in ipairs(rows) do addQuest(r) end
        end
    end
    local d=distance2(x,y,p)
    for _,a in ipairs(anchors[id] or {}) do
        if a.instance==p.instance and (a.worldX~=x or a.worldY~=y) and distance2(a.worldX,a.worldY,p)<=d then return false end
    end
    return true
end

function N.Find(id,x,y,instance,side)
    local db=A.db
    local list=id and db and db.recordNPCs and db.npcSightings and db.npcSightings[id]
    if not list then return end
    side=side or faction()
    for _,p in ipairs(list) do
        if p.side==side and p.instance==instance and distance2(x,y,p)<=200^2 and closest(id,x,y,p) then return p end
    end
end

function N.Command(arg)
    if arg=='on' or arg=='off' then
        A.db.recordNPCs=arg=='on'
        if A.SyncSettings then A.SyncSettings() end
        A.Refresh()
    elseif tonumber(arg) then
        local list=A.db.npcSightings[tonumber(arg)]
        if not list then A.Print('No interaction recorded for this NPC.');return end
        for _,p in ipairs(list) do
            local b=A.CrossingData.maps[p.mapID]
            A.Print(string.format('%s (%s) - %s %.1f, %.1f (%s)',p.name,p.side,b and b.name or p.mapID,
                p.x*100,p.y*100,p.exact and 'NPC' or 'interaction'))
        end
        return
    end
    A.Print(string.format('NPC recording %s. %d saved locations. /mapperly npcs on, off or <NPC ID>.',
        A.db.recordNPCs and 'on' or 'off',count))
end
