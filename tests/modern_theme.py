"""Reload actual settings and create fresh frames in a new Lua 5.1 runtime."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / '.test-deps'))
from lupa.lua51 import LuaRuntime


def session(saved, show=True):
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute((root / 'tests/wow.lua').read_text())
    lua.execute("""
        fakeUI(); A={}; local create=CreateFrame
        CreateFrame=function(kind,...)
            local f=create(kind,...)
            if kind=='FontString' then f.GetStringWidth=function(s) return #s:GetText()*7 end end
            f.SetBackdropColor=function(s,...) s.fill={...} end
            f.SetBackdropBorderColor=function(s,...) s.border={...} end
            f.SetHitRectInsets=function(s,...) s.hit={...} end
            return f
        end
        function save(t)
            if type(t)=='string' then return string.format('%q',t) end
            if type(t)~='table' then return tostring(t) end
            local fields={}
            for k,v in pairs(t) do fields[#fields+1]='['..save(k)..']='..save(v) end
            return '{'..table.concat(fields,',')..'}'
        end
        A.UpdateOpacity=function() end; A.Refresh=function() end
        function choose(k) local b=A.themeChoices[k];b:GetScript('OnClick')(b) end
        ReloadUI=function() error('reload must be player initiated') end
    """)
    for name in ['Store', 'Theme', 'Buttons', 'Dialogs', 'Pins', 'Roads', 'RouteStyle', 'NavigationSettings', 'Settings']:
        lua.execute('assert(loadstring(...))("Mapperly",A)', (root / (name+'.lua')).read_text(encoding='utf-8-sig'))
    lua.execute('A.InitStore('+saved+')')
    if show:
        lua.execute('A.ShowSettings()')
    return lua


if __name__ == '__main__':
    from PIL import Image
    atlas = root/'Media/ModernSwitch.tga'
    assert atlas.read_bytes()[2] == 2
    with Image.open(atlas) as image:
        assert image.size == (64,64) and image.mode == 'RGBA'
        mask = image.getchannel('A')
        assert mask.getpixel((0,0)) == 0 and mask.getpixel((1,16)) == 255
        assert mask.getpixel((0,32)) == 0 and mask.getpixel((16,48)) == 255
    for old in ['gatherly', 'original']:
        db = "{theme='%s',layoutVersion=2,position={x=17,y=-22},scale=.8,iconSize=26,reveal=false}" % old
        lua = session(db)
        lua.globals().old = old
        lua.execute("""
            assert(A.themeChoices.modern,'missing Modern appearance choice')
            choose('modern')
            assert(A.themeChoices.modern.active and A.themeReloadHint:IsShown() and A.settingsWindow.mapperlyThemeStyle==old)
            local late=A.Dialogs.Card(UIParent,0,0,50,50)
            assert(late.mapperlyThemeStyle==old,'pending theme leaked into newly created frame')
            choose(old);assert(A.themeChoices[old].active and not A.themeReloadHint:IsShown())
        """)
        lua = session(lua.eval('save(A.db)'))
        assert lua.eval('A.settingsWindow.mapperlyThemeStyle') == old
        lua.execute("choose('modern')")
        lua = session(lua.eval('save(A.db)'))
        lua.execute("""
            assert(A.settingsWindow.mapperlyThemeStyle=='modern' and A.themeChoices.modern.active)
            local f,tab=A.settingsWindow,A.settingsTabs.display
            assert(f.fill[1]==19/255 and f.border[2]==64/255)
            assert(tab.activeLine:IsShown() and tab.caption.textColor[1]==245/255)
            assert(not A.settingsTabs.layers.activeLine:IsShown())
            local b=A.settingsTabs.layers
            assert(b.face.color[1]==44/255)
            b:GetScript('OnEnter')(b);assert(b.face.color[1]==59/255)
            b:GetScript('OnMouseDown')(b);assert(b.face.color[1]==64/255)
            b:Disable();assert(b.face.color[1]==34/255)
            b:Enable();b:GetScript('OnLeave')(b)
            local warning=A.Dialogs.Label(f,'Warning',0,0,'GameFontRed')
            warning:SetTextColor(1,.1,.1);A.Theme.Apply()
            assert(warning.textColor[2]==.1)
            local on,off=A.settingsControls.coordinates,A.settingsControls.reveal
            assert(on:GetChecked() and not off:GetChecked())
            assert(on.thumb.point[4]>0 and off.thumb.point[4]<0 and off.hit[2]<0)
            assert(on.track.texture=='Interface\\\\AddOns\\\\Mapperly\\\\Media\\\\ModernSwitch')
            assert(A.smartRoutingCheck.track and A.smartRoutingCheck.hit[2]<0)
            assert(A.settingsControls.continent_mail.track and not A.settingsControls.continent_mail.hit)
            assert(not A.tramsCheck:IsEnabled() and A.tramsCheck:GetChecked() and A.tramsCheck.thumb:GetAlpha()<1)
            off:Disable();assert(off.track:GetAlpha()<1 and off.thumb.point[4]<0)
            off:SetChecked(true);assert(off.thumb.point[4]>0 and off.thumb:GetAlpha()<1)
            off:Enable();assert(off.thumb:GetAlpha()==1)
            off:GetScript('OnClick')(off);assert(A.db.reveal)
            assert(A.db.position.x==17 and A.db.position.y==-22 and A.db.scale==.8 and A.db.iconSize==26)
        """)
        lua = session(lua.eval('save(A.db)'))
        assert lua.eval("A.settingsWindow.mapperlyThemeStyle=='modern' and A.settingsControls.reveal:GetChecked()")
        lua.globals().old = old
        lua.execute("choose(old); assert(A.settingsWindow.mapperlyThemeStyle=='modern' and A.themeChoices[old].active)")
        lua = session(lua.eval('save(A.db)'))
        assert lua.eval('A.settingsWindow.mapperlyThemeStyle') == old
        assert lua.eval("A.settingsControls.coordinates.template=='UICheckButtonTemplate' and A.db.reveal and A.db.position.x==17")
    print('PASS: both legacy themes, pending selection and cancellation, Modern reload, switch states and restoration')
