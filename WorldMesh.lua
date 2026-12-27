-- Each continent pack contains immutable compressed tiles. IDs are local to
-- an instance: a 64x64 ADT key in the high bits, a polygon in the low 16.
local _,A=...
local W={}
A.WorldMesh=W
local floor,min,max=math.floor,math.min,math.max
local tileSize=1600/3
local units=tileSize/2048
local packs,unavailable,views={},{},{}
local directions={[0]=0,1,-1,64,-64}
local cache,age={},0
local used=0
local limit=6*1024*1024
local function nameFor(instance)
    if instance==0 then return 'Mapperly_Mesh_East' end
    if instance==1 then return 'Mapperly_Mesh_West' end
    return 'Mapperly_Mesh_Islands'
end

function Mapperly_RegisterWalkingMesh(name,version,tiles)
    if version==1 and type(tiles)=='table' and not packs[name] then packs[name]=tiles end
end

local function load(instance)
    local name=nameFor(instance)
    if packs[name] then return packs[name] end
    if unavailable[name] or not C_AddOns or not C_AddOns.LoadAddOn or
       (InCombatLockdown and InCombatLockdown()) then return end
    local ok,loaded,reason=pcall(C_AddOns.LoadAddOn,name)
    if not ok or not loaded and (reason=='MISSING' or reason=='DISABLED') then unavailable[name]=true end
    return packs[name]
end

local function word(s,i)
    local a,b=s:byte(i,i+1)
    return a+b*256
end
local function offset(s,i)
    local a,b,c=s:byte(i,i+2)
    return a+b*256+c*65536
end
local function inflate(encoded)
    local raw=C_EncodingUtil.DecodeBase64(encoded)
    return raw and C_EncodingUtil.DecompressString(raw,Enum.CompressionMethod.Zlib)
end
local function tile(mesh,key)
    local index=mesh.instance*4096+key
    age=age+1
    local item=cache[index]
    if item then item.used=age;return item.data end
    local encoded=mesh.pack[index]
    if not encoded then return end
    local ok,raw=pcall(inflate,encoded)
    if not ok or type(raw)~='string' or #raw<776 or #raw>limit then return end
    local last=3+(257+word(raw,1))*3
    if last+2>#raw or offset(raw,last)~=#raw then return end
    while used+#raw>limit do
        local oldest,at
        for k,v in pairs(cache) do
            if not at or v.used<at then oldest,at=k,v.used end
        end
        used=used-#cache[oldest].data
        cache[oldest]=nil
    end
    cache[index]={data=raw,used=age}
    used=used+#raw
    return raw
end
local function row(mesh,id)
    local data=tile(mesh,floor(id/65536))
    local n=id%65536
    if not data or n<1 or n>word(data,1) then return end
    local i=3+(256+n)*3
    return data:sub(offset(data,i)+1,offset(data,i+3))
end
function W.Get(map)
    if views[map] then return views[map] end
    local m=A.CrossingData and A.CrossingData.maps[map]
    if not m or not C_EncodingUtil or not C_EncodingUtil.DecodeBase64 or not C_EncodingUtil.DecompressString
        or not Enum or not Enum.CompressionMethod or not Enum.CompressionMethod.Zlib then return end
    local pack=load(m.instance)
    if not pack then return end
    local mesh={width=m.width,height=m.height,instance=m.instance,pack=pack,
        originX=m.west-32*tileSize,originY=m.north-32*tileSize,world=true}
    mesh.polys=setmetatable({},{__index=function(_,id) return row(mesh,id) end})
    views[map]=mesh
    return mesh
end

function W.Position(s,i,mesh,id)
    local key=floor(id/65536)
    local a,b,c,d,e,f=s:byte(i,i+5)
    return mesh.originX+((key%64)*2048+a+b*256)*units,
        mesh.originY+(floor(key/64)*2048+c+d*256)*units,(e+f*256-32768)/5
end
function W.Neighbor(s,i,id)
    local a,b,dir=s:byte(i,i+2)
    if a==0 and b==0 then return 0 end
    return (floor(id/65536)+directions[dir])*65536+a+b*256
end
function W.Region(mesh,id)
    local s=mesh.polys[id]
    return s and word(s,7)
end
function W.FloorPenalty(mesh,id)
    local levels=mesh.pack[-1-mesh.instance]
    local size=levels and levels:byte(W.Region(mesh,id))
    return size and max(0,79-size)*.14 or 0
end

-- The cell directory precedes polygon offsets. Include adjacent cells
-- when the projection radius straddles a cell or ADT boundary.
function W.Near(mesh,pos,radius)
    local step=tileSize/16
    local x,y=pos.x-mesh.originX,pos.y-mesh.originY
    local result,seen={},{}
    for j=max(0,floor((y-radius)/step)),min(1023,floor((y+radius)/step)) do
        for i=max(0,floor((x-radius)/step)),min(1023,floor((x+radius)/step)) do
            local key=floor(j/16)*64+floor(i/16)
            local s=tile(mesh,key)
            if s then
                local cell=3+((j%16)*16+i%16)*3
                for k=offset(s,cell)+1,offset(s,cell+3),2 do
                    local id=key*65536+word(s,k)
                    if not seen[id] then result[#result+1]=id;seen[id]=true end
                end
            end
        end
    end
    return result
end
