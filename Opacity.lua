local _,A=...
local hookedMap,targetAlpha,settingAlpha
local function applyAlpha(f)
    if settingAlpha then return end
    local current=f:GetAlpha()
    if issecretvalue and issecretvalue(current) then return end
    if math.abs(current-targetAlpha)<.001 then return end
    settingAlpha=true
    f:SetAlpha(targetAlpha)
    settingAlpha=false
end

-- A late fade can write every frame between movement polls. Restore the
-- selected value in the same call, without interfering with OnHide cleanup.
local function onMapAlphaChanged(f)
    if f==A.map and f:IsShown() then applyAlpha(f) end
end

function A.UpdateOpacity(takeOwnership)
    local f=A.map
    if not f or not A.db then return end
    local moving
    if type(IsPlayerMoving)=='function' then moving=IsPlayerMoving()
    else moving=(GetUnitSpeed('player') or 0)>0 end
    targetAlpha=A.db.compact and (moving and A.db.movingAlpha or A.db.alpha) or 1
    if hookedMap~=f then
        hooksecurefunc(f,'SetAlpha',onMapAlphaChanged)
        hookedMap=f
    end
    -- WorldMap OnShow registers a second, deferred movement fader. Remove both
    -- its active and pending registration before applying our own preferences.
    if takeOwnership and PlayerMovementFrameFader and PlayerMovementFrameFader.RemoveFrame then
        PlayerMovementFrameFader.RemoveFrame(f)
    end
    applyAlpha(f)
end
