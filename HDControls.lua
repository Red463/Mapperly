local _,A=...
local missing='Install and enable Mapperly HD Maps to use HD maps.'

local function available()
    return A.HDOptions and A.HDOptions.Available()
end
local function toggle()
    if available() then A.HDOptions.Toggle() end
end

function A.RefreshHDControls()
    local ready=not not available()
    local hd=ready and A.HDOptions.Enabled()
    local b=A.hdFooterButton
    if b then
        b:SetText(ready and not hd and 'Standard maps' or 'HD maps')
        b.active=hd
        b:SetEnabled(ready)
        b.disabledHover:SetShown(not ready)
        b:UpdateVisual()
        b:RefreshTooltip()
    end
    local c=A.hdSettingCheck
    if c then
        c:SetEnabled(ready);c:SetChecked(hd)
        c.label:SetAlpha(ready and 1 or .6)
        c.help:SetShown(not ready)
    end
end

function A.CreateHDFooter(footer)
    if A.hdFooterButton then return end
    local b=A.CreateMapButton(footer,'HD maps',94,0,toggle)
    b:ClearAllPoints();b:SetPoint('RIGHT',footer,'RIGHT',-5,0);b:SetSize(110,18)
    local paint=b.UpdateVisual
    function b:UpdateVisual()
        paint(self)
        if self:IsEnabled() then return end
        self.caption:SetTextColor(.65,.65,.65)
        self.face:SetColorTexture(.12,.12,.12,1)
        self.rim:SetColorTexture(.32,.32,.32,1)
        for _,edge in ipairs(self.borders) do edge:SetColorTexture(.32,.32,.32,1) end
    end
    A.AttachButtonTooltip(b,function()
        if not available() then return missing end
        return A.HDOptions.Enabled() and 'Switch to standard maps' or 'Switch to HD maps'
    end)
    -- Disabled buttons do not receive normal hover in every Forever widget skin.
    -- This frame covers precisely the disabled button and has no click action.
    local hover=CreateFrame('Frame',nil,b)
    hover:SetAllPoints(b);hover:EnableMouse(true)
    hover:SetScript('OnEnter',function(self)
        GameTooltip:SetOwner(self,'ANCHOR_LEFT');GameTooltip:SetText(missing);GameTooltip:Show()
    end)
    local function dismiss(self) if GameTooltip:IsOwned(self) then GameTooltip:Hide() end end
    hover:SetScript('OnLeave',dismiss);hover:SetScript('OnHide',dismiss)
    b.disabledHover=hover;A.hdFooterButton=b
    A.RefreshHDControls()
end

function A.CreateHDSetting(parent)
    if A.hdSettingCheck then return end
    local U=A.Dialogs
    local c=U.Check(parent);c:SetSize(24,24);c:SetPoint('TOPLEFT',parent,'TOPLEFT',5,-68)
    c.label=U.Label(parent,'Use HD maps',31,73)
    c:SetHitRectInsets(0,-2-c.label:GetStringWidth(),0,0)
    U.CheckAction(c,c.label,toggle)
    c.help=U.Label(parent,missing,130,68,'GameFontDisableSmall')
    c.help:SetWidth(167);c.help:SetJustifyH('LEFT');c.help:SetWordWrap(true)
    A.hdSettingCheck=c
    A.RefreshHDControls()
end
