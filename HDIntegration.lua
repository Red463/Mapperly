-- The optional artwork pack depends on Mapperly and registers after core startup.
local _,A=...
local function compatible(pack)
    if type(pack)~="table" or pack.api~=1 or pack.build~="1.60.1.70959" then return end
    local d=pack.data
    if type(d)~="table" or type(d.byID)~="table" or type(d.list)~="table" or #d.list==0 then return end
    for _,m in ipairs(d.list) do
        if type(m)~="table" or type(m.id)~="number" or type(m.art)~="number" or d.byID[m.id]~=m or
            type(m.name)~="string" or type(m.continent)~="string" or type(m.byFile)~="table" or
            type(m.keys)~="table" or type(m.groups)~="table" or #m.groups==0 then return end
        local total=0
        for i,g in ipairs(m.groups) do
            if type(g)~="table" or type(g.id)~="number" or ((i==1)~=(g.id==0)) or type(g.name)~="string" or
                type(g.tiles)~="table" or (i==1 and #g.tiles==0) then return end
            for _,tile in ipairs(g.tiles) do
                if type(tile)~="table" or type(tile[1])~="string" then return end
                for n=2,7 do if type(tile[n])~="number" then return end end
                total=total+1
            end
        end
        if total~=m.expected then return end
    end
    return d
end
function Mapperly_RegisterHDMapPack(pack)
    local data=compatible(pack)
    if not data or A.HDData then return end
    A.HDData=data
    if A.map and A.HDMaps then A.HDMaps.Attach(A.map);A.HDMaps.Refresh() end
    if A.RefreshHDControls then A.RefreshHDControls() end
end
local O={};A.HDOptions=O
function O.Available() return A.HDData~=nil end
function O.Enabled() return O.Available() and (not A.db or A.db.useHDMaps~=false) end
function O.Toggle()
    if not A.db or not O.Available() then return end
    A.db.useHDMaps=not O.Enabled()
    if A.HDMaps then A.HDMaps.UsePreference();A.HDMaps.Refresh() end
    if A.RefreshHDControls then A.RefreshHDControls() end
end
