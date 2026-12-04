"""Check the actual ZIP, its Lua placements, and the real button callbacks."""
from pathlib import Path
import hashlib
import io
import json
import sys
from zipfile import ZipFile

here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'.test-deps'))
from lupa.lua51 import LuaRuntime
from PIL import Image

artifact,source=map(Path,sys.argv[1:])
manifest=json.loads((source/'manifest.json').read_text(encoding='utf8'))
lua=LuaRuntime(unpack_returned_tuples=True)
lua.execute((root/'tests/wow.lua').read_text(encoding='utf8'))
lua.execute('fakeUI();A={}')
with ZipFile(artifact) as z,ZipFile(root/'dist/Mapperly-1.2.14.zip') as original:
    names=z.namelist()
    assert z.testzip() is None and len(names)==len(set(names))
    prefix='Mapperly/Media/ElwynnHD/'
    media={n for n in names if n.startswith(prefix)}
    assert len(media)==30 and all(n.endswith('.tga') for n in media)
    stable=set(original.namelist())
    assert set(names)-stable==media|{'Mapperly/'+n for n in ('ElwynnArt.lua','ElwynnPreview.lua','docs/Elwynn-HD-preview.md')}
    assert stable<=set(names)
    changed={n for n in stable if z.read(n)!=original.read(n)}
    assert changed=={'Mapperly/'+n for n in ('Map.lua','Reveal.lua','Mapperly.toc','Data/ReleaseNotes.lua','docs/release-highlights.md')}
    toc=z.read('Mapperly/Mapperly.toc').decode()
    files=[s.strip() for s in toc.splitlines() if s.strip() and not s.startswith('#')]
    assert all('Mapperly/'+s in names for s in files)
    assert files.index('ElwynnArt.lua')<files.index('ElwynnPreview.lua')<files.index('Core.lua')
    for n in names:
        if n.endswith('.lua'): lua.execute('assert(loadstring(...))',z.read(n).decode('utf-8-sig'))
    def load(name):
        lua.execute('assert(loadstring(...))("Mapperly",A)',z.read('Mapperly/'+name+'.lua').decode('utf-8-sig'))
    for n in ['Buttons','Reveal','ElwynnArt','ElwynnPreview']: load(n)
    d=lua.globals().A.ElwynnArt; groups=list(d.groups.values())
    expected=[dict(worldMapOverlayID=0,tiles=manifest['baseTiles']),*manifest['patches']]
    assert len(groups)==len(expected)==13
    images={}
    for g,ref in zip(groups,expected):
        assert g.id==ref['worldMapOverlayID'] and len(g.tiles)==len(ref['tiles'])
        if g.id: assert d['keys'][':'.join(map(str,ref['size']+ref['offset']))]==g.id
        tiles=[]
        for t,r in zip(g.tiles.values(),ref['tiles']):
            p=t[1].replace('\\','/')+'.tga';assert p==r['path']
            raw=z.read(prefix+p);assert hashlib.sha256(raw).hexdigest()==r['sha256']
            assert [t[2],t[3]]==r['mapXY'] and [t[4],t[5]]==r['visible']
            im=Image.open(io.BytesIO(raw))
            w,h=im.size
            assert t[6]*w==2*t[4] and t[7]*h==2*t[5]
            tiles.append((im.crop((0,0,round(t[6]*w),round(t[7]*h))),(2*t[2],2*t[3])))
        images[g.id]=tiles
    for all_on,ref in [(False,'Elwynn-hidden-base.png'),(True,'Elwynn-fully-explored-from-layers.png')]:
        canvas=Image.new('RGBA',(2*d.w,2*d.h))
        for group,tiles in images.items():
            if group==0 or all_on:
                for tile,xy in tiles: canvas.alpha_composite(tile,xy)
        expected_pixels=Image.open(source/'Previews'/ref).convert('RGBA')
        assert canvas.tobytes()==expected_pixels.tobytes(),ref
    print('PASS: 30 TGA hashes, all logical offsets and visible UVs, standalone ZIP, TOC and Lua 5.1 syntax.')
    print('PASS: hidden and all-on images reconstructed from packaged Lua and TGAs match the two supplied references pixel-for-pixel.')
    # Verify the stock metadata for this art agrees with the manifest's patch
    # geometry AND tile order, not just the dimensions in our own table.
    load('Data/MapReveal')
    native_rows=lua.globals().A.MapReveal[2153]
    assert len(list(native_rows.keys()))==12
    import re
    for p in manifest['patches']:
        key=':'.join(map(str,p['size']+p['offset']))
        assert list(map(int,re.findall(r'\d+',native_rows[key])))==[t['fileDataID'] for t in p['tiles']]
lua.execute((here/'exercise.lua').read_text(encoding='utf8'))
print('PASS: button clicks, independent discovery, native tint and suppression, exploration refresh, geometry, road test and restoration.')
client=root.parent/'output/mapperly-client-ui-forever/Interface/AddOns'
if (client/'Blizzard_SharedMapDataProviders/MapExplorationDataProvider.lua').exists():
    lua.execute('fakeUI();A={};function CreateFromMixins() return {} end;ceil=math.ceil;mod=math.fmod')
    with ZipFile(artifact) as z:
        for n in ['Buttons','Reveal','Data/MapReveal','ElwynnArt','ElwynnPreview']: load(n)
    for file in ['Blizzard_SharedMapDataProviders/MapExplorationDataProvider.lua','Blizzard_MapCanvas/Blizzard_MapCanvasDetailLayer.lua']:
        lua.execute((client/file).read_text(encoding='utf-8-sig'))
    lua.execute((here/'native_layers.lua').read_text(encoding='utf8'))
    print('PASS: local Forever UI source -- stock detail and exploration texture pool rebuilds, stock dim overlay restoration.')
else:
    print('NOT RUN: optional local Forever UI source fixture was unavailable.')
