"""Exercise core and pack load order plus native exploration/detail mixins in Lua 5.1."""
import argparse
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = here.parents[1]
p = argparse.ArgumentParser()
p.add_argument("--repo", type=Path, default=root)
p.add_argument("--client", type=Path)
p.add_argument("--scenario", choices=("boot", "renderer", "all"), default="all")
opt = p.parse_args()
sys.path.insert(0, str(opt.repo/".test-deps"))
from lupa.lua51 import LuaRuntime

def read(path):
    return path.read_text(encoding="utf-8-sig")

def boot(pack):
    l = LuaRuntime(unpack_returned_tuples=True)
    l.execute(read(root/"tests/wow.lua"))
    l.execute("fakeUI(); A={}; function CreateFromMixins() return {} end; ceil=math.ceil; mod=math.fmod")
    # Execute the runtime slice in the order the client will actually load it.
    addon = root
    toc = read(addon/"Mapperly.toc").splitlines()
    deps = next(line for line in toc if line.startswith("## OptionalDeps:"))
    assert "Mapperly_HDMaps" not in deps.split(":",1)[1].replace(","," ").split()
    wanted = {n+".lua" for n in ("Buttons","Dialogs","Store","Data/MapReveal","Reveal","HDIntegration","HDMaps","HDTest","Core")}
    selected = [line.strip().replace("\\","/") for line in toc if line.strip().replace("\\","/") in wanted]
    assert set(selected)==wanted and selected.index("HDIntegration.lua")<selected.index("HDMaps.lua")<selected.index("HDTest.lua")<selected.index("Core.lua")
    for name in selected:
        l.execute("assert(loadstring(...))('Mapperly',A)",read(addon/name))
    if pack == "real":
        packdir = root/"Mapperly_HDMaps"
        l.execute("packNamespace={}")
        for entry in read(packdir/"Mapperly_HDMaps.toc").splitlines():
            if entry.strip().endswith(".lua"):
                l.execute("assert(loadstring(...))('Mapperly_HDMaps',packNamespace)", read(packdir/entry.strip().replace("\\","/")))
    elif pack:
        l.execute("Mapperly_RegisterHDMapPack("+pack+")")
    return l

if opt.scenario != "renderer":
    for pack in (None,"{api=2,build='1.60.1.70959',data={}}","{api=1,build='unknown',data={}}","{api=1,build='1.60.1.70959',data={list={},byID={}}}"):
        l = boot(pack)
        l.execute("""
        assert(A.HDOptions, "Core must provide HD options when the pack is unavailable")
        A.InitStore({useHDMaps=false})
        assert(not A.HDOptions.Available() and not A.HDOptions.Enabled())
        A.HDOptions.Toggle(); assert(A.db.useHDMaps==false and not A.HDMaps.Render())
        local msg; A.Print=function(s) msg=s end
        SlashCmdList.MAPPERLY('hdtest'); assert(msg=="Install and enable Mapperly HD Maps to use HD maps." and not A.HDMaps.open)
        """)
    l = boot("real")
    l.execute("""
    A.InitStore({}); assert(A.HDOptions.Available() and A.HDOptions.Enabled())
    local updates=0; A.RefreshHDControls=function() updates=updates+1 end
    A.HDOptions.Toggle(); assert(A.db.useHDMaps==false and not A.HDOptions.Enabled() and updates==1)
    A.InitStore(A.db); assert(not A.HDOptions.Enabled())
    """)
    # A fresh interpreter represents each UI reload. Serialize the actual saved value.
    saved = l.eval("A.db.useHDMaps")
    for pack, available in ((None,False),("real",True)):
        l = boot(pack)
        l.execute("A.InitStore({useHDMaps=...})",saved)
        assert l.eval("A.HDOptions.Available()")==available
        assert not l.eval("A.HDOptions.Enabled()") and l.eval("A.db.useHDMaps")==saved
    print("PASS no pack, incompatible pack, empty inventory, default HD, disabled slash command, and saved Standard across removal/reinstall.")
if opt.scenario != "boot":
    l = boot("real")
    client = opt.client or opt.repo.parent/"output/mapperly-client-ui-forever/Interface/AddOns"
    for name in ("Blizzard_SharedMapDataProviders/MapExplorationDataProvider.lua","Blizzard_MapCanvas/Blizzard_MapCanvasDetailLayer.lua"):
        l.execute(read(client/name))
    l.execute(read(here/"runtime_renderer.lua"))
