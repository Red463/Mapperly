"""Attach the actual map window and check its Modern chrome and existing inputs."""
from modern_theme import session, root


def map_session():
    lua=session("{theme='modern'}",show=False)
    for name in ['Shell','MapDrawer','Map']:
        lua.execute('assert(loadstring(...))("Mapperly",A)',(root/(name+'.lua')).read_text(encoding='utf-8-sig'))
    lua.execute("""
        A.version='1.2.14-preview.2'
        InCombatLockdown=function() return false end
        function hooksecurefunc() end
        for _,key in ipairs({'Refresh','UpdateOpacity','AttachZoneLevels','AttachMapInteractions','QueueViewportFit'}) do A[key]=function() end end
        local f=WorldMapFrame
        f.BorderFrame=CreateFrame('Frame',nil,f)
        f.BorderFrame.MaximizeMinimizeFrame=CreateFrame('Frame',nil,f.BorderFrame)
        f.QuestLog=CreateFrame('Frame',nil,f);f.QuestLog.QuestsFrame=false
        f.IsMaximized=function() return false end
        f.NavBar=CreateFrame('Frame',nil,f)
        f.WorldMapTrackingPinButton=CreateFrame('Button',nil,f)
        A.AttachMap()
    """)
    return lua


if __name__=='__main__':
    lua=map_session()
    lua.execute("""
        local trim=A.mapThemeTrim
        assert(not trim.themeChrome,'Modern still created Classic portrait trim')
        assert(trim.backdrop.edgeSize==1 and not trim.backdrop.bgFile,'front border must leave canvas visible')
        assert(trim.mouse==false and trim.border[1]==62/255)
        assert(trim.base:GetParent()==A.map and trim.base.color[1]==19/255)
        assert(A.bar.badge:GetParent()==A.bar and A.bar.badge.point[1]=='LEFT' and A.bar.badge:GetHeight()<A.headerHeight)
        assert(A.brandText:IsShown() and A.brandText.point[1]=='CENTER' and A.brandText.textColor[1]==245/255)
        assert(A.closeButton:GetScript('OnClick') and A.bar:GetScript('OnDragStart') and A.controls.size:GetScript('OnClick'))
        assert(not A.map.BorderFrame:IsShown() and not A.map.NavBar:IsShown())
        assert(A.bar:GetWidth()==A.layoutWidth and A.actionRail.fill[1]==19/255 and A.footer.fill[1]==19/255)
        assert(A.zoneHeading.point[2]==A.map.ScrollContainer and A.zoneHeading.fontSize==18)
        for _,compact in ipairs({true,false}) do
            A.db.compact=compact;A.ApplyLayout(true)
            assert(A.bar:GetWidth()==A.layoutWidth and A.railTopOffset==A.headerHeight)
        end
        A.ShowSettings('settings');assert(A.drawerKey=='settings' and A.settingsWindow:IsShown() and A.brandText:IsShown())
        A.Theme.Set('gatherly');assert(trim:IsShown() and not trim.themeChrome)
    """)
    print('PASS: Modern world-map border, badge, title and controls in both sizes and with the settings drawer open')
