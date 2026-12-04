-- WoW loads the required core first. Older cores without the HD API stay usable.
local _,pack=...
if type(Mapperly_RegisterHDMapPack)=="function" then
    Mapperly_RegisterHDMapPack({api=1,build="1.60.1.70959",data=pack.HDData})
end
