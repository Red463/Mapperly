local _,A=...
-- Keep all ten rows and footer actions inside the compact map drawer.
local layerRowHeight=20
local function changed(layout)
    if layout and A.map then A.ApplyLayout() end
    A.UpdateOpacity();A.Refresh()
end

function A.UpdateMarkerPreview()
    for _,preview in ipairs(A.markerPreviews or {}) do
        preview.icon:SetSize(A.db.iconSize,A.db.iconSize)
        A.SetPinTexture(preview.icon,preview.category,nil,A.db.iconSize)
    end
end

function A.ShowSettings(drawerKey)
    if not A.settingsWindow then A.CreateSettings() end
    A.SyncSettings()
    A.Dialogs.Show(A.settingsWindow,drawerKey)
end

function A.SyncSettings()
    if not A.settingsControls then return end
    A.settingsSyncing=true
    for key,c in pairs(A.settingsControls) do
        if key=='questPane' then c:SetChecked(A.drawerKey=='settings' and A.db.questPane or A.QuestPaneSelected())
        elseif c.kind=='check' then c:SetChecked(A.db[key])
        elseif c.kind=='filter' then c:SetChecked(A.db.filters[key])
        elseif c.kind=='continent' then c:SetChecked(A.db.continentFilters[c.category])
        elseif c.kind=='color' then
            local r,g,b=unpack(A.db[key] or c.defaultColor)
            c.swatch:SetColorTexture(r,g,b,1)
        else c:SetValue(A.db[key]*c.factor);c.valueText:SetText(c.format(A.db[key]*c.factor)) end
    end
    for name,b in pairs(A.themeChoices or {}) do b.active=(A.db.pendingTheme or A.db.theme)==name;b:UpdateVisual() end
    if A.themeReloadHint then A.themeReloadHint:SetShown(A.db.pendingTheme~=nil) end
    A.settingsSyncing=nil;A.UpdateMarkerPreview()
    if A.NavigationSettings then A.NavigationSettings.Sync() end
    if A.RefreshHDControls then A.RefreshHDControls() end
end

local function check(parent,key,text,x,y,layout,kind)
    local c=A.Dialogs.Check(parent)
    local size=kind and layerRowHeight or 24
    c:SetSize(size,size);c:SetPoint('TOPLEFT',parent,'TOPLEFT',x,-y)
    local label
    if text then
        label=A.Dialogs.Label(parent,text,x+26,y+5)
        c:SetHitRectInsets(0,-2-label:GetStringWidth(),0,0)
    end
    c.kind=kind or 'check';c.category=key
    A.settingsControls[kind=='continent' and 'continent_'..key or key]=c
    A.Dialogs.CheckAction(c,label,function(self)
        local on=not not self:GetChecked()
        if key=='questPane' then
            if A.drawerKey=='settings' then A.db.questPane=on else A.SelectQuestPane(on) end
            return
        end
        if kind=='continent' then A.db.continentFilters[key]=on
        elseif kind=='filter' then A.db.filters[key]=on else A.db[key]=on end
        changed(layout)
    end)
end

local function slider(parent,key,text,x,y,width,lo,hi,step,factor,layout,format)
    local U=A.Dialogs
    U.Label(parent,text,x,y,'GameFontNormalSmall')
    local s=CreateFrame('Slider',nil,parent,'BackdropTemplate')
    s.kind='slider';s.factor=factor;s.format=format
    s:SetOrientation('HORIZONTAL');s:SetSize(width,16);s:SetPoint('TOPLEFT',parent,'TOPLEFT',x,-y-21)
    s:SetBackdrop({bgFile='Interface\\Buttons\\UI-SliderBar-Background',edgeFile='Interface\\Buttons\\UI-SliderBar-Border',tile=true,tileSize=8,edgeSize=8,insets={left=3,right=3,top=3,bottom=3}})
    s:SetThumbTexture('Interface\\Buttons\\UI-SliderBar-Button-Horizontal')
    local thumb=s:GetThumbTexture();if thumb then thumb:SetSize(24,24) end
    s:SetMinMaxValues(lo,hi);s:SetValueStep(step);s:SetObeyStepOnDrag(true)
    s:EnableMouse(true);s:SetHitRectInsets(0,0,-4,-4)
    s.valueText=U.Label(parent,'',x+width-38,y,'GameFontHighlightSmall')
    s.valueText:SetWidth(38);s.valueText:SetJustifyH('RIGHT')
    A.settingsControls[key]=s
    s:SetScript('OnValueChanged',function(_,v)
        if A.settingsSyncing then return end
        v=math.max(lo,math.min(hi,math.floor((v-lo)/step+.5)*step+lo))
        A.db[key]=v/factor;s.valueText:SetText(format(v))
        if key=='iconSize' then A.UpdateMarkerPreview() end
        if layout~=nil then changed(layout) end
    end)
end

local function buildLocationPing(page)
    local U=A.Dialogs
    local options=A.locationPingOptions
    local pulse,count=options.duration,options.count
    local card=U.Card(page,10,117,306,136)
    local colour=U.Action(card,'Ring colour',10,10,126,function()
        local picker=ColorPickerFrame
        if not picker or not picker.SetupColorPickerAndShow then return end
        local original=A.db.locationPingColor
        local r,g,b=unpack(original or options.color)
        picker:SetupColorPickerAndShow({r=r,g=g,b=b,hasOpacity=false,
            swatchFunc=function() A.db.locationPingColor={picker:GetColorRGB()};A.SyncSettings() end,
            cancelFunc=function() A.db.locationPingColor=original;A.SyncSettings() end})
    end)
    local swatch=U.Card(card,145,11,26,26):CreateTexture(nil,'ARTWORK')
    swatch:SetPoint('TOPLEFT',2,-2);swatch:SetPoint('BOTTOMRIGHT',-2,2)
    colour.kind,colour.defaultColor,colour.swatch='color',options.color,swatch
    A.settingsControls.locationPingColor=colour
    slider(card,'locationPingDuration','Duration per pulse',10,51,134,pulse.min*10,pulse.max*10,1,10,nil,
        function(v) return string.format('%.1f s',v/10) end)
    slider(card,'locationPingCount','Pulse count',162,51,134,count.min,count.max,1,1,nil,tostring)
    U.Action(card,'Reset defaults',10,98,126,function()
        A.db.locationPingColor=nil
        A.db.locationPingDuration=pulse.default
        A.db.locationPingCount=count.default
        A.SyncSettings()
    end)
    local recording=U.Card(page,10,258,306,70)
    check(recording,'recordNPCs','Record NPC locations',5,4)
    U.Label(recording,'Use local sightings for services and quests.',9,33,'GameFontDisableSmall')
    U.Label(recording,'View saved locations with /mapperly npcs.',9,48,'GameFontDisableSmall')
end

local function buildDisplay(display)
    local U=A.Dialogs
    local tabs,pages={},{}
    local function selectDisplay(selected)
        for key,page in pairs(pages) do
            page:SetShown(key==selected)
            tabs[key].active=key==selected
            tabs[key]:UpdateVisual()
        end
    end
    for _,key in ipairs({'general','sizes','location'}) do
        local page=CreateFrame('Frame',nil,display);page:SetAllPoints(display)
        pages[key]=page
    end
    tabs.general=U.Action(display,'General',10,84,88,function() selectDisplay('general') end,'secondary')
    tabs.sizes=U.Action(display,'Size & opacity',102,84,108,function() selectDisplay('sizes') end,'secondary')
    tabs.location=U.Action(display,'My Location',214,84,102,function() selectDisplay('location') end,'secondary')
    selectDisplay('general')
    buildLocationPing(pages.location)

    local general=pages.general
    local theme=U.Card(general,10,117,306,87)
    U.Label(theme,'Appearance theme',8,5,'GameFontNormal')
    A.themeChoices={}
    A.themeChoices.gatherly=U.Action(theme,'Default',6,25,138,function() A.Theme.Set('gatherly') end,'choice')
    A.themeChoices.original=U.Action(theme,'Minimal Charcoal',148,25,152,function() A.Theme.Set('original') end,'choice')
    A.themeChoices.modern=U.Action(theme,'Modern',6,55,138,function() A.Theme.Set('modern') end,'choice')
    A.themeReloadHint=U.Label(theme,'Use /reload when ready.',150,63,'GameFontDisableSmall')

    local map=U.Card(general,10,207,306,98)
    U.Label(map,'Map display',8,3,'GameFontNormal')
    check(map,'coordinates','Coordinates',5,20)
    check(map,'reveal','Reveal unexplored',149,20)
    check(map,'locked','Lock position',5,44,true)
    check(map,'questPane','Show quest log',149,44,true)
    if A.CreateHDSetting then A.CreateHDSetting(map) end
    U.Action(general,'Reset map position',10,309,171,function() A.ResetMapPosition();changed(false) end)

    local card=U.Card(pages.sizes,10,117,306,163)
    local percent=function(v) return string.format('%d%%',v) end
    slider(card,'scale','Compact map',10,10,134,50,110,1,100,true,percent)
    slider(card,'iconSize','Marker size',162,10,134,12,36,1,1,false,function(v) return string.format('%d px',v) end)
    U.Label(card,'Marker preview',10,65,'GameFontDisableSmall')
    for i,category in ipairs({'inn','mail','dungeon','flight'}) do
        local icon=card:CreateTexture(nil,'ARTWORK');icon:SetPoint('CENTER',card,'TOPLEFT',123+(i-1)*48,-70)
        A.markerPreviews[#A.markerPreviews+1]={icon=icon,category=category}
    end
    U.Label(card,'Compact map opacity',10,95,'GameFontNormal')
    slider(card,'alpha','Stationary',10,116,134,20,100,5,100,false,percent)
    slider(card,'movingAlpha','Moving',162,116,134,20,100,5,100,false,percent)
end

local function buildLayers(page)
    local U=A.Dialogs
    local names={mail='Mailboxes',inn='Inns',dungeon='Dungeon entrances',raid='Raid entrances',spirithealer='Spirit healers',flight='Flight masters',transport='Boats and zeppelins',portal='Portals (manual)',border='Zone exits',notes='Custom notes'}
    local card=U.Card(page,10,83,306,223)
    U.Label(card,'Location',6,3,'GameFontNormalSmall')
    U.Label(card,'Show',192,3,'GameFontNormalSmall')
    U.Label(card,'Continents',240,3,'GameFontNormalSmall')
    for i,key in ipairs(A.categories) do
        local row=CreateFrame('Frame',nil,card)
        row:SetPoint('TOPLEFT',card,'TOPLEFT',2,-(19+(i-1)*layerRowHeight));row:SetSize(302,layerRowHeight)
        local bg=row:CreateTexture(nil,'BACKGROUND');bg:SetAllPoints(row);bg:SetColorTexture(1,1,1,i%2==1 and .035 or 0)
        local icon=row:CreateTexture(nil,'ARTWORK');icon:SetSize(layerRowHeight,layerRowHeight);icon:SetPoint('LEFT',row,'LEFT',5,0)
        A.SetPinTexture(icon,key,nil,layerRowHeight);A.settingsLayerIcons[key]=icon
        U.Label(row,names[key],32,4)
        check(row,key,nil,195,0,false,'filter')
        check(row,key,nil,256,0,false,'continent')
    end
    local function setAll(on)
        for _,key in ipairs(A.categories) do A.db.filters[key]=on end
        A.SyncSettings();changed()
    end
    U.Action(page,'Show all',10,309,94,function() setAll(true) end)
    U.Action(page,'Hide all',108,309,94,function() setAll(false) end)
end

function A.CreateSettings()
    if A.settingsWindow then return end
    local U=A.Dialogs
    local f=U.ToolWindow('MapperlySettingsWindow','Settings','Changes save automatically',333,343)
    A.settingsWindow=f;A.settingsControls={};A.settingsLayerIcons={};A.markerPreviews={}
    local pages={};A.settingsTabs={}
    local function selectPage(selected)
        for key,page in pairs(pages) do page:SetShown(key==selected) end
        U.Tabs(A.settingsTabs,selected)
        A.SyncSettings()
    end
    local names={display='Display',layers='Layers',navigation='Navigation'}
    for i,key in ipairs({'display','layers','navigation'}) do
        local page=CreateFrame('Frame',nil,f);page:SetAllPoints(f)
        pages[key]=page;f[key..'Page']=page
        A.settingsTabs[key]=U.Action(f,names[key],10+(i-1)*103,52,100,function() selectPage(key) end,'tab')
    end
    buildDisplay(pages.display)
    buildLayers(pages.layers)
    if A.NavigationSettings then A.NavigationSettings.Build(pages.navigation) end
    U.Action(f,'Done',215,309,101,function() f:Hide() end)
    selectPage('display')
    f:Hide()
end
