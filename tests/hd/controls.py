"""Exercise the real footer, Display page and theme/layout code on the project's Lua 5.1 UI fixture."""
import argparse
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument("--repo", type=Path, default=root, help="Checkout with .test-deps")
args = parser.parse_args()
sys.path.insert(0, str(args.repo / ".test-deps"))
runner = root / "tests/run.py"
# Reuse the native widget and map fixture up to the point where it loads the TOC.
setup, marker, _ = runner.read_text(encoding="utf-8").partition("module_names = ")
assert marker
for theme in ("gatherly", "original", "modern"):
    scope = {"__file__": str(runner)}
    exec(compile(setup, str(runner), "exec"), scope)
    lua = scope["lua"]
    for entry in (root / "Mapperly.toc").read_text(encoding="utf-8-sig").splitlines():
        if entry.endswith(".lua") and not entry.startswith(("HD", "Libs/", "#")):
            lua.execute("assert(loadstring(...))('Mapperly',A)", (root / entry).read_text(encoding="utf-8-sig"))
    if (root / "HDControls.lua").is_file():
        lua.execute("assert(loadstring(...))('Mapperly',A)", (root / "HDControls.lua").read_text())
    lua.execute("A.db.theme=...", theme)
    lua.execute("""
    local present,preference,toggles=false,true,0
    A.HDOptions={
        Available=function() return present end,
        Enabled=function() return present and preference end,
        Toggle=function() toggles=toggles+1;preference=not preference;A.RefreshHDControls() end,
    }
    A.AttachMap()
    A.CreateSettings()
    local b=A.hdFooterButton
    assert(b and b:IsShown(),'footer must always have a visible map-art button')
    local check=A.hdSettingCheck
    assert(check and not check:IsEnabled(),'Display must disable Use HD maps without a pack')
    assert(check.label:GetText()=='Use HD maps')
    local explanation='Install and enable Mapperly HD Maps to use HD maps.'
    assert(check.help:IsShown() and check.help:GetText()==explanation)
    assert(not b:IsEnabled() and not check:GetChecked())
    local hover=b.disabledHover
    assert(hover and hover:GetParent()==b and hover.all==b and hover:IsShown() and hover.mouseMotion,
           'a disabled footer button needs an enabled hover receiver')
    hover:GetScript('OnEnter')(hover)
    assert(GameTooltip:IsOwned(hover) and GameTooltip:GetText()==explanation)
    assert(not hover:GetScript('OnClick'))
    hover:GetScript('OnLeave')(hover)
    assert(not GameTooltip:IsShown())
    b:GetScript('OnClick')(b);check:GetScript('OnClick')(check)
    assert(toggles==0 and preference,'unavailable controls must never forward clicks')
    A.Theme.Apply()
    local color=b.caption.textColor
    assert(color and color[1]==color[2] and color[2]==color[3],'disabled button must remain grey after repaint')
    for _,compact in ipairs({true,false}) do
        for _,width in ipairs({1024,1920}) do
            UIParent:SetWidth(width);A.db.compact=compact;A.db.scale=.5;A.ApplyLayout()
            assert(b:GetParent()==A.footer and b.point[1]=='RIGHT' and b.point[2]==A.footer and b.point[3]=='RIGHT')
            local right=A.footer:GetWidth()+b.point[4]-b:GetWidth()
            assert(A.coordinateText.point[4]+A.coordinateText:GetWidth()<right,'coordinates overlap the button')
            A.db.coordinates=false;A.UpdateCoordinates();assert(A.coordinateText:GetText()=='' and b:IsShown())
            A.db.coordinates=true;A.UpdateCoordinates();assert(A.coordinateText:GetText():find('Cursor:',1,true))
        end
    end
    present=true;A.RefreshHDControls()
    assert(b:IsEnabled() and check:IsEnabled() and not check.help:IsShown() and not hover:IsShown())
    assert(b:GetText()=='HD maps' and check:GetChecked())
    b:GetScript('OnClick')(b)
    assert(b:GetText()=='Standard maps' and not check:GetChecked() and toggles==1)
    check:SetChecked(true);check:GetScript('OnClick')(check)
    assert(b:GetText()=='HD maps' and check:GetChecked() and toggles==2)
    A.map.GetMapID=function() return 999999 end
    A.SyncSettings()
    assert(preference and b:IsEnabled() and check:GetChecked(),'unsupported maps must retain the preference')
    local window=A.settingsWindow
    A.AttachMap();A.ShowSettings();A.CreateSettings()
    assert(A.settingsWindow==window,'repeated setup must reuse the window hosting the switch')
    assert(b==A.hdFooterButton and check==A.hdSettingCheck)
    A.HDOptions=nil;A.RefreshHDControls()
    assert(not b:IsEnabled() and not check:IsEnabled() and check.help:IsShown())
    """)
    # Exercise the real distributed pack, option module and SavedVariables after the UI contract tests.
    lua.execute("assert(loadstring(...))('Mapperly',A)", (root / "HDIntegration.lua").read_text())
    pack = root / "Mapperly_HDMaps"
    lua.execute("P={}")
    for entry in (pack / "Mapperly_HDMaps.toc").read_text().splitlines():
        if entry.endswith(".lua"):
            lua.execute("assert(loadstring(...))('Mapperly_HDMaps',P)", (pack / entry).read_text())
    lua.execute("""
    local b,c=A.hdFooterButton,A.hdSettingCheck
    A.db.useHDMaps=nil;A.RefreshHDControls()
    assert(b:IsEnabled() and c:GetChecked() and b:GetText()=='HD maps')
    b:GetScript('OnClick')(b)
    assert(A.db.useHDMaps==false and not c:GetChecked() and b:GetText()=='Standard maps')
    c:SetChecked(true);c:GetScript('OnClick')(c)
    assert(A.db.useHDMaps==true and c:GetChecked() and b:GetText()=='HD maps')
    """)
    print(f"PASS {theme}: both footer layouts, disabled hover, grey state, settings synchronization")
